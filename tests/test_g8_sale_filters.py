"""Offline unit and contract tests for Stage 2-4 G8 Zillow Sale filters."""

from copy import deepcopy
import math
from urllib.parse import parse_qsl, quote, urlsplit

import pytest

from filter.functions.state_contract import (
    FilterStateConflictError,
    REQUIRED_FRAGMENT_KEYS,
    empty_fragment,
    validate_fragment,
)
from filter.functions.state_merger import merge_filter_fragments
from filter.functions.url_state_adapter import (
    SearchQueryStateError,
    extract_search_query_state,
    merge_fragments_into_url,
    replace_search_query_state,
)
from filter.functions.validation import (
    FilterValidationError,
    validate_filter_fragment,
    validate_json_state,
)
from filter.sale.amenities import build_amenities_fragment
from filter.sale.basement import build_basement_fragment
from filter.sale.beds_baths import build_beds_baths_fragment
from filter.sale.commute import build_commute_fragment
from filter.sale.listing_status import build_listing_status_fragment
from filter.sale.listing_type import build_listing_type_fragment
from filter.sale.monthly_payment import build_monthly_payment_fragment
from filter.sale.parking import build_parking_fragment
from filter.sale.price_reduction import build_price_reduction_fragment
from filter.sale.senior_55_plus import build_senior_55_plus_fragment
from filter.sale.single_story import build_single_story_fragment
from filter.sale.tours import build_tours_fragment
from filter.sale.views import build_views_fragment


# ---------------------------------------------------------------------------
# Stage 2: Fragment contract and validation
# ---------------------------------------------------------------------------

def test_contract_empty_fragment_returns_independent_containers():
    first = empty_fragment()
    second = empty_fragment()

    assert tuple(first.keys()) == REQUIRED_FRAGMENT_KEYS

    first["filter_state"]["ac"] = {"value": True}
    first["clear_filter_state_keys"].append("pool")

    assert second["filter_state"] == {}
    assert second["clear_filter_state_keys"] == []


def test_contract_rejects_mixed_type_extra_keys():
    bad = empty_fragment()
    bad["extra_str"] = 1
    bad[99] = 2

    with pytest.raises(ValueError, match="extra="):
        validate_fragment(bad)


def test_contract_rejects_intra_fragment_conflicts():
    set_and_clear = empty_fragment()
    set_and_clear["filter_state"]["sto"] = {"value": True}
    set_and_clear["clear_filter_state_keys"].append("sto")

    with pytest.raises(FilterStateConflictError):
        validate_fragment(set_and_clear)

    root_and_path = empty_fragment()
    root_and_path["filter_state"]["beds"] = {"min": 2}
    root_and_path["clear_filter_state_paths"] = [("beds", "min")]

    with pytest.raises(FilterStateConflictError):
        validate_fragment(root_and_path)

    overlapping_paths = empty_fragment()
    overlapping_paths["clear_filter_state_paths"] = [
        ("beds",),
        ("beds", "min"),
    ]

    with pytest.raises(FilterStateConflictError):
        validate_fragment(overlapping_paths)


def test_validation_wraps_contract_and_json_errors():
    with pytest.raises(FilterValidationError):
        validate_filter_fragment({"filter_state": {}})

    with pytest.raises(FilterValidationError):
        validate_json_state({"bad": math.nan})

    with pytest.raises(FilterValidationError):
        validate_json_state({"bad_inf": math.inf})

    with pytest.raises(FilterValidationError):
        validate_json_state({1: "non-string-key"})


# ---------------------------------------------------------------------------
# Stage 3: Merger behavior
# ---------------------------------------------------------------------------

def test_merger_rejects_cross_fragment_root_conflicts():
    first = build_parking_fragment(has_garage=True)
    second = build_parking_fragment(has_garage=False)

    with pytest.raises(FilterStateConflictError):
        merge_filter_fragments({}, [first, second])


def test_merger_rejects_top_level_set_clear_conflicts():
    top_set = empty_fragment()
    top_set["top_level"]["commuteLat"] = 40.393322

    top_clear = empty_fragment()
    top_clear["clear_top_level_keys"].append("commuteLat")

    with pytest.raises(FilterStateConflictError):
        merge_filter_fragments({}, [top_set, top_clear])


def test_merger_rejects_root_and_nested_path_conflicts():
    root_fragment = empty_fragment()
    root_fragment["filter_state"]["beds"] = {"min": 2}

    path_fragment = empty_fragment()
    path_fragment["clear_filter_state_paths"] = [("beds", "min")]

    with pytest.raises(FilterStateConflictError):
        merge_filter_fragments({}, [root_fragment, path_fragment])


def test_merger_rejects_malformed_base_states():
    with pytest.raises(TypeError):
        merge_filter_fragments("not-a-mapping", [])

    with pytest.raises(TypeError):
        merge_filter_fragments({"filterState": ["not-a-dict"]}, [])

    with pytest.raises(ValueError):
        merge_filter_fragments({"": 1}, [])


def test_merger_nested_path_clearing_is_safe_and_preserves_siblings():
    base = {
        "usersSearchTerm": "Greeley, CO",
        "listPriceActive": True,
        "filterState": {
            "parks": {"min": 1},
            "beds": {"min": 2, "max": 4},
            "baths": {"min": 1.5},
        },
    }
    original = deepcopy(base)

    clear_fragment = empty_fragment()
    clear_fragment["clear_filter_state_paths"] = [
        ("beds", "min"),
        ("baths", "min"),
        ("missing", "nested", "key"),
    ]

    merged_once = merge_filter_fragments(base, [clear_fragment])
    merged_twice = merge_filter_fragments(merged_once, [clear_fragment])

    assert base == original
    assert merged_once == merged_twice
    assert merged_once["filterState"]["beds"] == {"max": 4}
    assert "baths" not in merged_once["filterState"]
    assert merged_once["filterState"]["parks"] == {"min": 1}
    assert merged_once["usersSearchTerm"] == "Greeley, CO"
    assert merged_once["listPriceActive"] is True


# ---------------------------------------------------------------------------
# Stage 3: URL state adapter
# ---------------------------------------------------------------------------

def test_url_adapter_preserves_unrelated_query_pairs():
    initial_json = (
        '{"usersSearchTerm":"Greeley, CO",'
        '"filterState":{"parks":{"min":1}}}'
    )

    url = (
        "https://zillow.com"
        "?tag=first&blank="
        f"&searchQueryState={quote(initial_json, safe='')}"
        "&tag=second&trailing=#map"
    )

    updated_url = merge_fragments_into_url(
        url,
        [
            build_monthly_payment_fragment(minimum=1000, maximum=2000),
            build_beds_baths_fragment(
                minimum_bedrooms=2,
                minimum_bathrooms=1.5,
            ),
            build_amenities_fragment(waterfront=True),
            build_views_fragment(water=True),
        ],
    )

    parts = urlsplit(updated_url)
    assert parts.fragment == "map"

    pairs = parse_qsl(parts.query, keep_blank_values=True)

    unrelated_pairs = [
        (key, value)
        for key, value in pairs
        if key != "searchQueryState"
    ]

    assert unrelated_pairs == [
        ("tag", "first"),
        ("blank", ""),
        ("tag", "second"),
        ("trailing", ""),
    ]

    decoded = extract_search_query_state(updated_url)

    assert decoded["usersSearchTerm"] == "Greeley, CO"
    assert decoded["filterState"]["parks"] == {"min": 1}
    assert decoded["filterState"]["mcp"] == {
        "min": 1000,
        "max": 2000,
    }
    assert decoded["filterState"]["beds"] == {"min": 2}
    assert decoded["filterState"]["baths"] == {"min": 1.5}
    assert decoded["filterState"]["wat"] == {"value": True}
    assert decoded["filterState"]["watv"] == {"value": True}


def test_url_adapter_replace_preserves_input_state():
    initial_state = {
        "usersSearchTerm": "Greeley, CO",
        "filterState": {"parks": {"min": 1}},
    }
    original = deepcopy(initial_state)

    url = (
        "https://zillow.com"
        f"?searchQueryState={quote('{}', safe='')}"
    )

    replaced = replace_search_query_state(url, initial_state)

    assert initial_state == original
    assert extract_search_query_state(replaced) == original


def test_url_adapter_rejects_missing_search_query_state():
    with pytest.raises(SearchQueryStateError):
        extract_search_query_state("https://zillow.com")

    with pytest.raises(SearchQueryStateError):
        replace_search_query_state("https://zillow.com", {})


def test_url_adapter_rejects_duplicate_search_query_state():
    encoded = quote("{}", safe="")
    duplicate_url = (
        "https://zillow.com"
        f"?searchQueryState={encoded}"
        f"&searchQueryState={encoded}"
    )

    with pytest.raises(SearchQueryStateError):
        extract_search_query_state(duplicate_url)

    with pytest.raises(SearchQueryStateError):
        replace_search_query_state(duplicate_url, {})


# ---------------------------------------------------------------------------
# F01: Monthly payment
# ---------------------------------------------------------------------------

def test_f01_monthly_payment_sets_both_bounds():
    fragment = validate_filter_fragment(
        build_monthly_payment_fragment(
            minimum=1000,
            maximum=2000,
        )
    )

    assert fragment["filter_state"] == {
        "mcp": {"min": 1000, "max": 2000}
    }


def test_f01_monthly_payment_preserves_existing_sibling_bound():
    fragment = build_monthly_payment_fragment(
        minimum=1250,
        maximum=None,
    )

    merged = merge_filter_fragments(
        {"filterState": {"mcp": {"max": 3000}}},
        [fragment],
    )

    assert merged["filterState"]["mcp"] == {
        "min": 1250,
        "max": 3000,
    }


def test_f01_monthly_payment_clears_when_both_bounds_are_empty():
    fragment = validate_filter_fragment(
        build_monthly_payment_fragment(
            minimum=None,
            maximum=None,
        )
    )

    assert "mcp" in fragment["clear_filter_state_keys"]


def test_f01_monthly_payment_treats_whitespace_as_empty():
    fragment = validate_filter_fragment(
        build_monthly_payment_fragment(
            minimum="   ",
            maximum=2000,
        )
    )

    assert fragment["filter_state"] == {
        "mcp": {"max": 2000}
    }


@pytest.mark.parametrize(
    "kwargs",
    [
        {"minimum": 0, "maximum": 1000},
        {"minimum": -50, "maximum": 1000},
        {"minimum": True, "maximum": 1000},
        {"minimum": "abc", "maximum": 1000},
        {"minimum": 2500, "maximum": 2000},
    ],
)
def test_f01_monthly_payment_rejects_invalid_bounds(kwargs):
    with pytest.raises((TypeError, ValueError)):
        build_monthly_payment_fragment(**kwargs)


# ---------------------------------------------------------------------------
# F02: Beds and baths
# ---------------------------------------------------------------------------

def test_f02_beds_baths_preserves_fractional_bathroom_values():
    fragment = validate_filter_fragment(
        build_beds_baths_fragment(
            minimum_bedrooms=3,
            minimum_bathrooms=1.5,
        )
    )

    assert fragment["filter_state"] == {
        "beds": {"min": 3},
        "baths": {"min": 1.5},
    }


def test_f02_beds_baths_partial_clear_preserves_sibling_values():
    fragment = build_beds_baths_fragment(
        minimum_bedrooms=None,
        minimum_bathrooms=2.5,
    )

    merged = merge_filter_fragments(
        {
            "filterState": {
                "beds": {"min": 3, "max": 5},
                "baths": {"min": 1.0, "max": 4.0},
            }
        },
        [fragment],
    )

    assert merged["filterState"]["beds"] == {"max": 5}
    assert merged["filterState"]["baths"] == {
        "min": 2.5,
        "max": 4.0,
    }


@pytest.mark.parametrize(
    "kwargs",
    [
        {"minimum_bedrooms": 0, "minimum_bathrooms": None},
        {"minimum_bedrooms": True, "minimum_bathrooms": None},
        {"minimum_bedrooms": None, "minimum_bathrooms": -1.0},
        {"minimum_bedrooms": None, "minimum_bathrooms": math.nan},
    ],
)
def test_f02_beds_baths_rejects_invalid_values(kwargs):
    with pytest.raises((TypeError, ValueError)):
        build_beds_baths_fragment(**kwargs)


# ---------------------------------------------------------------------------
# F03: Listing type
# ---------------------------------------------------------------------------

def test_f03_listing_type_encodes_visible_and_hidden_options():
    fragment = validate_filter_fragment(
        build_listing_type_fragment(
            selections={
                "by_owner": False,
                "by_agent": True,
                "hidden_foreclosed": True,
            }
        )
    )

    assert fragment["filter_state"] == {
        "fsbo": {"value": False},
        "pmf": {"value": True},
    }

    assert "fsba" in fragment["clear_filter_state_keys"]


def test_f03_listing_type_clears_all_options_when_unselected():
    fragment = validate_filter_fragment(
        build_listing_type_fragment(selections=None)
    )

    assert len(fragment["clear_filter_state_keys"]) == 7


# ---------------------------------------------------------------------------
# F04: Listing status
# ---------------------------------------------------------------------------

def test_f04_listing_status_standard_selection_uses_default_omission():
    fragment = validate_filter_fragment(
        build_listing_status_fragment(status="coming_soon")
    )

    # The selected standard status is represented by omission.
    assert "lscmsn" not in fragment["filter_state"]
    assert "lscmsn" not in fragment["clear_filter_state_keys"]

    # Other standard statuses are explicitly excluded.
    assert fragment["filter_state"] == {
        "lsact": {"value": False},
        "lszp": {"value": False},
    }

    # Refinement statuses are cleared.
    assert set(fragment["clear_filter_state_keys"]) == {
        "abo",
        "pnd",
    }


def test_f04_listing_status_refinement_selection():
    fragment = validate_filter_fragment(
        build_listing_status_fragment(
            status="pending_under_contract"
        )
    )

    assert fragment["filter_state"]["pnd"] == {"value": True}
    assert fragment["filter_state"]["lsact"] == {"value": False}
    assert fragment["filter_state"]["lscmsn"] == {"value": False}
    assert fragment["filter_state"]["lszp"] == {"value": False}


def test_f04_listing_status_clear():
    fragment = validate_filter_fragment(
        build_listing_status_fragment(status=None)
    )

    assert set(fragment["clear_filter_state_keys"]) == {
        "lsact",
        "lscmsn",
        "lszp",
        "abo",
        "pnd",
    }


def test_f04_listing_status_rejects_unknown_status():
    with pytest.raises((TypeError, ValueError)):
        build_listing_status_fragment(status="not_a_real_status")


# ---------------------------------------------------------------------------
# F05: Tours
# ---------------------------------------------------------------------------

def test_f05_tours_support_independent_toggles():
    fragment = validate_filter_fragment(
        build_tours_fragment(
            open_house=True,
            tour_3d=False,
            showcase=True,
        )
    )

    assert fragment["filter_state"] == {
        "open": {"value": True},
        "shwcs": {"value": True},
    }

    assert "3d" in fragment["clear_filter_state_keys"]


# ---------------------------------------------------------------------------
# F06: Garage
# ---------------------------------------------------------------------------

def test_f06_garage_filter_does_not_own_parking_spots():
    enabled = validate_filter_fragment(
        build_parking_fragment(has_garage=True)
    )

    assert enabled["filter_state"] == {
        "gar": {"value": True}
    }
    assert "parks" not in enabled["filter_state"]
    assert "parks" not in enabled["clear_filter_state_keys"]


def test_f06_clearing_garage_preserves_parking_spots():
    disabled = validate_filter_fragment(
        build_parking_fragment(has_garage=False)
    )

    assert disabled["clear_filter_state_keys"] == ["gar"]

    merged = merge_filter_fragments(
        {
            "filterState": {
                "parks": {"min": 2},
                "gar": {"value": True},
            }
        },
        [disabled],
    )

    assert merged["filterState"] == {
        "parks": {"min": 2}
    }


# ---------------------------------------------------------------------------
# F07: Basement
# ---------------------------------------------------------------------------

def test_f07_basement_rejects_children_when_parent_is_disabled():
    with pytest.raises(ValueError):
        build_basement_fragment(
            has_basement=False,
            finished=True,
        )

    with pytest.raises(ValueError):
        build_basement_fragment(
            has_basement=False,
            unfinished=True,
        )


def test_f07_basement_finished_selection_clears_unfinished():
    fragment = validate_filter_fragment(
        build_basement_fragment(
            has_basement=True,
            finished=True,
            unfinished=False,
        )
    )

    assert fragment["filter_state"] == {
        "hbas": {"value": True},
        "basf": {"value": True},
    }

    assert fragment["clear_filter_state_keys"] == ["basu"]


def test_f07_basement_parent_clear_removes_all_basement_keys():
    fragment = validate_filter_fragment(
        build_basement_fragment(
            has_basement=False,
        )
    )

    assert set(fragment["clear_filter_state_keys"]) == {
        "hbas",
        "basf",
        "basu",
    }


# ---------------------------------------------------------------------------
# F08: Single story
# ---------------------------------------------------------------------------

def test_f08_single_story_enable():
    fragment = validate_filter_fragment(
        build_single_story_fragment(True)
    )

    assert fragment["filter_state"] == {
        "sto": {"value": True}
    }


def test_f08_single_story_disable():
    fragment = validate_filter_fragment(
        build_single_story_fragment(False)
    )

    assert fragment["clear_filter_state_keys"] == ["sto"]


# ---------------------------------------------------------------------------
# F09: 55+ community
# ---------------------------------------------------------------------------

def test_f09_senior_55_plus_include_clears_filter():
    fragment = validate_filter_fragment(
        build_senior_55_plus_fragment("include")
    )

    assert fragment["clear_filter_state_keys"] == ["55plus"]
    assert "55plus" not in fragment["filter_state"]


def test_f09_senior_55_plus_only_uses_approved_encoding():
    fragment = validate_filter_fragment(
        build_senior_55_plus_fragment("only")
    )

    assert fragment["filter_state"] == {
        "55plus": {"value": "o"}
    }


def test_f09_senior_55_plus_rejects_unknown_mode():
    with pytest.raises((TypeError, ValueError)):
        build_senior_55_plus_fragment("invalid")


# ---------------------------------------------------------------------------
# F10: Popular amenities
# ---------------------------------------------------------------------------

def test_f10_amenities_support_independent_toggles():
    fragment = validate_filter_fragment(
        build_amenities_fragment(
            ac=True,
            pool=False,
            waterfront=True,
        )
    )

    assert fragment["filter_state"] == {
        "ac": {"value": True},
        "wat": {"value": True},
    }

    assert fragment["clear_filter_state_keys"] == ["pool"]


# ---------------------------------------------------------------------------
# F11: Views
# ---------------------------------------------------------------------------

def test_f11_views_support_independent_toggles():
    fragment = validate_filter_fragment(
        build_views_fragment(
            city=True,
            mountain=False,
            park=True,
            water=True,
        )
    )

    assert fragment["filter_state"] == {
        "cityv": {"value": True},
        "parkv": {"value": True},
        "watv": {"value": True},
    }

    assert fragment["clear_filter_state_keys"] == ["mouv"]


def test_f11_water_view_does_not_conflict_with_waterfront_amenity():
    merged = merge_filter_fragments(
        {},
        [
            build_amenities_fragment(waterfront=True),
            build_views_fragment(water=True),
        ],
    )

    assert merged["filterState"]["wat"] == {"value": True}
    assert merged["filterState"]["watv"] == {"value": True}


# ---------------------------------------------------------------------------
# F12: Commute
# ---------------------------------------------------------------------------

def test_f12_commute_clear_removes_destination_and_all_commute_settings():
    fragment = validate_filter_fragment(
        build_commute_fragment(None)
    )

    assert set(fragment["clear_filter_state_keys"]) == {
        "comDest",
        "comMode",
        "comTime",
        "comMax",
    }

    assert set(fragment["clear_top_level_keys"]) == {
        "commuteLat",
        "commuteLng",
    }


def test_f12_commute_rejects_boolean_coordinate():
    with pytest.raises(TypeError):
        build_commute_fragment(
            {
                "text": "Greeley, CO",
                "latitude": True,
                "longitude": -104.67,
            }
        )


# ---------------------------------------------------------------------------
# F13: Price reduction
# ---------------------------------------------------------------------------

def test_f13_price_reduction_enable():
    fragment = validate_filter_fragment(
        build_price_reduction_fragment(True)
    )

    assert fragment["filter_state"] == {
        "onlyPriceReduction": {"value": True}
    }


def test_f13_price_reduction_disable():
    fragment = validate_filter_fragment(
        build_price_reduction_fragment(False)
    )

    assert fragment["clear_filter_state_keys"] == [
        "onlyPriceReduction"
    ]