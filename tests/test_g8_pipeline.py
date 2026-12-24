"""Offline unit tests for filter.sale.pipeline."""

from copy import deepcopy
from urllib.parse import parse_qsl, quote, urlsplit

import pytest

from filter.functions.state_contract import FilterStateConflictError
from filter.functions.url_state_adapter import (
    SearchQueryStateError,
    extract_search_query_state,
)
from filter.functions.validation import FilterValidationError
from filter.sale import pipeline
from filter.sale.pipeline import (
    apply_sale_filters_to_url,
    build_sale_filter_fragments,
)


def _make_url(state_json: str) -> str:
    return (
        "https://zillow.com"
        "?tag=first&blank=&"
        f"searchQueryState={quote(state_json, safe='')}"
        "&tag=second&trailing=#map"
    )


def test_pipeline_reexports_existing_exception_classes():
    assert pipeline.FilterStateConflictError is FilterStateConflictError
    assert pipeline.FilterValidationError is FilterValidationError
    assert pipeline.SearchQueryStateError is SearchQueryStateError


def test_absent_sale_filters_returns_url_unchanged():
    url = _make_url('{"usersSearchTerm":"Greeley, CO","filterState":{"parks":{"min":2}}}')
    assert apply_sale_filters_to_url(url, None) == url
    assert apply_sale_filters_to_url(url, {"parking_spots": 2}) == url


def test_empty_sale_filters_clears_previous_g8_state_and_preserves_g6():
    initial = (
        '{"usersSearchTerm":"Greeley, CO","listPriceActive":true,'
        '"commuteLat":40.393322,"commuteLng":-104.67152,'
        '"filterState":{"parks":{"min":2},"beds":{"min":3,"max":5},'
        '"gar":{"value":true},"wat":{"value":true},"watv":{"value":true},'
        '"comDest":{"value":"Greeley, CO"}}}'
    )
    url = _make_url(initial)
    updated = apply_sale_filters_to_url(
        url,
        {"parking_spots": 2, "sale_filters": {}},
    )
    parts = urlsplit(updated)
    assert parts.fragment == "map"
    pairs = parse_qsl(parts.query, keep_blank_values=True)
    assert [(k, v) for k, v in pairs if k != "searchQueryState"] == [
        ("tag", "first"),
        ("blank", ""),
        ("tag", "second"),
        ("trailing", ""),
    ]

    decoded = extract_search_query_state(updated)
    assert decoded["usersSearchTerm"] == "Greeley, CO"
    assert decoded["listPriceActive"] is True
    assert "commuteLat" not in decoded
    assert "commuteLng" not in decoded
    assert decoded["filterState"] == {
        "parks": {"min": 2},
        "beds": {"max": 5},
    }


def test_full_sale_filters_payload_maps_all_13_builders_without_mutating_input():
    dest = {
        "text": "Greeley, CO",
        "latitude": 40.393322,
        "longitude": -104.67152,
    }
    payload = {
        "parking_spots": 1,
        "sale_filters": {
            "monthly_payment": {"minimum": 1000, "maximum": 2200},
            "beds_baths": {"minimum_bedrooms": 2, "minimum_bathrooms": 1.5},
            "listing_type": {"by_owner": False, "hidden_foreclosed": True},
            "listing_status": "coming_soon",
            "tours": {"open_house": True, "tour_3d": True, "showcase": True},
            "parking": {"has_garage": True},
            "basement": {"has_basement": True, "finished": True, "unfinished": False},
            "single_story": {"single_story_only": True},
            "senior_55_plus": "only",
            "amenities": {"ac": True, "pool": True, "waterfront": True},
            "views": {"city": True, "mountain": True, "park": True, "water": True},
            "commute": {
                "destination": dest,
                "mode": "transit",
                "time": "rushHour",
                "max_minutes": 30,
            },
            "price_reduction": {"only_price_reduction": True},
        },
    }
    snapshot = deepcopy(payload)
    fragments = build_sale_filter_fragments(payload["sale_filters"])
    assert len(fragments) == 13
    assert payload == snapshot

    url = _make_url('{"usersSearchTerm":"Greeley, CO","filterState":{"parks":{"min":1}}}')
    updated = apply_sale_filters_to_url(url, payload)
    assert payload == snapshot

    decoded = extract_search_query_state(updated)
    fs = decoded["filterState"]
    assert fs["parks"] == {"min": 1}
    assert fs["mcp"] == {"min": 1000, "max": 2200}
    assert fs["beds"] == {"min": 2}
    assert fs["baths"] == {"min": 1.5}
    assert fs["fsbo"] == {"value": False}
    assert fs["pmf"] == {"value": True}
    assert "lscmsn" not in fs
    assert fs["gar"] == {"value": True}
    assert fs["wat"] == {"value": True}
    assert fs["watv"] == {"value": True}
    assert decoded["commuteLat"] == 40.393322
    assert decoded["commuteLng"] == -104.67152


def test_invalid_sale_filters_raise_validation_error():
    url = _make_url('{"filterState":{}}')
    with pytest.raises(FilterValidationError):
        apply_sale_filters_to_url(url, {"sale_filters": "not-a-dict"})
    with pytest.raises(FilterValidationError):
        apply_sale_filters_to_url(url, {"sale_filters": {"tours": "bad"}})
