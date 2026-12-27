from __future__ import annotations

import json
from urllib.parse import parse_qs, urlsplit

import pytest

from generate_outputs import LOT_SIZE_VALUES


# ---------------------------------------------------------------------
# Scenario inventory
# ---------------------------------------------------------------------

EXPECTED_SCENARIO_COUNT = 33

MAX_ONLY_SCENARIOS = [
    f"max-only/{name}"
    for name in LOT_SIZE_VALUES
] + [
    "max-only/no-max",
]

MIN_ONLY_SCENARIOS = [
    f"min-only/{name}"
    for name in LOT_SIZE_VALUES
] + [
    "min-only/no-min",
]

COMBINED_SCENARIOS = [
    "min-and-max",
]

ALL_SCENARIOS = (
    MAX_ONLY_SCENARIOS
    + MIN_ONLY_SCENARIOS
    + COMBINED_SCENARIOS
)


# ---------------------------------------------------------------------
# Inventory tests
# ---------------------------------------------------------------------

def test_manifest_contains_33_scenarios(manifest):
    assert len(manifest) == EXPECTED_SCENARIO_COUNT


def test_manifest_matches_expected_scenario_inventory(manifest):
    assert set(manifest) == set(ALL_SCENARIOS)


def test_all_scenario_directories_exist(scenario_dir):
    for scenario_name in ALL_SCENARIOS:
        assert scenario_dir(scenario_name).is_dir()


# ---------------------------------------------------------------------
# Source URL tests
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_source_url_exists(scenario_name, source_url):
    url = source_url(scenario_name)

    assert isinstance(url, str)
    assert url.strip()


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_source_url_uses_https(scenario_name, source_url):
    parsed = urlsplit(source_url(scenario_name))

    assert parsed.scheme == "https"


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_source_url_uses_zillow_host(scenario_name, source_url):
    parsed = urlsplit(source_url(scenario_name))

    assert parsed.hostname == "www.zillow.com"


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_source_url_uses_recently_sold_route(
    scenario_name,
    source_url,
    expected_route,
):
    parsed = urlsplit(source_url(scenario_name))

    assert parsed.path == expected_route


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_source_url_contains_exactly_one_search_query_state(
    scenario_name,
    source_url,
):
    parsed = urlsplit(source_url(scenario_name))

    query_parameters = parse_qs(
        parsed.query,
        keep_blank_values=True,
    )

    assert len(query_parameters.get("searchQueryState", [])) == 1


# ---------------------------------------------------------------------
# Expected output tests
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_expected_output_exists(scenario_name, scenario_dir):
    path = scenario_dir(scenario_name) / "expected_output.json"

    assert path.is_file()


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_expected_output_matches_independent_manifest(
    scenario_name,
    manifest,
    expected_output,
    expected_route,
):
    expected = {
        "filter_state": manifest[scenario_name],
        "route": expected_route,
    }

    assert expected_output(scenario_name) == expected


# ---------------------------------------------------------------------
# Actual adapter output tests
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_actual_output_exists(scenario_name, scenario_dir):
    path = (
        scenario_dir(scenario_name)
        / "fixture"
        / "actual_output.json"
    )

    assert path.is_file()


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_actual_output_matches_expected_output(
    scenario_name,
    expected_output,
    actual_output,
):
    assert actual_output(scenario_name) == expected_output(scenario_name)


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_adapter_output_matches_independent_manifest(
    scenario_name,
    source_url,
    adapter_filter_state,
    manifest,
):
    actual_filter_state = adapter_filter_state(
        source_url(scenario_name)
    )

    assert actual_filter_state == manifest[scenario_name]


# ---------------------------------------------------------------------
# Output structure and route tests
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_expected_output_has_required_structure(
    scenario_name,
    expected_output,
):
    output = expected_output(scenario_name)

    assert set(output) == {"filter_state", "route"}
    assert isinstance(output["filter_state"], dict)
    assert isinstance(output["route"], str)


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_actual_output_has_required_structure(
    scenario_name,
    actual_output,
):
    output = actual_output(scenario_name)

    assert set(output) == {"filter_state", "route"}
    assert isinstance(output["filter_state"], dict)
    assert isinstance(output["route"], str)


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_expected_route_is_recently_sold(
    scenario_name,
    expected_output,
    expected_route,
):
    assert expected_output(scenario_name)["route"] == expected_route


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_actual_route_is_recently_sold(
    scenario_name,
    actual_output,
    expected_route,
):
    assert actual_output(scenario_name)["route"] == expected_route


# ---------------------------------------------------------------------
# Lot filter structure and value tests
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_lot_filter_contains_only_min_or_max(
    scenario_name,
    actual_output,
):
    filter_state = actual_output(scenario_name)["filter_state"]

    if "lot" not in filter_state:
        return

    lot_state = filter_state["lot"]

    assert isinstance(lot_state, dict)
    assert set(lot_state).issubset({"min", "max"})


@pytest.mark.parametrize(
    "scenario_name",
    ALL_SCENARIOS,
)
def test_lot_bounds_are_integers(
    scenario_name,
    actual_output,
):
    filter_state = actual_output(scenario_name)["filter_state"]

    if "lot" not in filter_state:
        return

    for bound_name, value in filter_state["lot"].items():
        assert bound_name in {"min", "max"}

        # Exact type check prevents bool from passing as an integer.
        assert type(value) is int


# ---------------------------------------------------------------------
# Max-only scenarios
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    ("scenario_name", "expected_value"),
    [
        (f"max-only/{name}", value)
        for name, value in LOT_SIZE_VALUES.items()
    ],
)
def test_max_only_uses_lot_max(
    scenario_name,
    expected_value,
    actual_output,
):
    filter_state = actual_output(scenario_name)["filter_state"]

    assert filter_state == {
        "lot": {
            "max": expected_value,
        }
    }


def test_max_only_no_max_omits_lot_filter(actual_output):
    filter_state = actual_output("max-only/no-max")["filter_state"]

    assert "lot" not in filter_state
    assert filter_state == {}


# ---------------------------------------------------------------------
# Min-only scenarios
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    ("scenario_name", "expected_value"),
    [
        (f"min-only/{name}", value)
        for name, value in LOT_SIZE_VALUES.items()
    ],
)
def test_min_only_uses_lot_min(
    scenario_name,
    expected_value,
    actual_output,
):
    filter_state = actual_output(scenario_name)["filter_state"]

    assert filter_state == {
        "lot": {
            "min": expected_value,
        }
    }


def test_min_only_no_min_omits_lot_filter(actual_output):
    filter_state = actual_output("min-only/no-min")["filter_state"]

    assert "lot" not in filter_state
    assert filter_state == {}


# ---------------------------------------------------------------------
# Combined min-and-max scenario
# ---------------------------------------------------------------------

def test_min_and_max_contains_both_bounds(actual_output):
    filter_state = actual_output("min-and-max")["filter_state"]

    assert filter_state == {
        "lot": {
            "max": 4356000,
            "min": 435600,
        }
    }


def test_min_and_max_values_are_integers(actual_output):
    lot_state = actual_output("min-and-max")["filter_state"]["lot"]

    assert type(lot_state["min"]) is int
    assert type(lot_state["max"]) is int


def test_min_and_max_minimum_is_less_than_maximum(actual_output):
    lot_state = actual_output("min-and-max")["filter_state"]["lot"]

    assert lot_state["min"] < lot_state["max"]


# ---------------------------------------------------------------------
# Acre conversion evidence
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    ("scenario_name", "expected_square_feet"),
    [
        ("1-4acre", 10890),
        ("1-2acre", 21780),
        ("1acre", 43560),
        ("2acre", 87120),
        ("5acre", 217800),
        ("10acre", 435600),
        ("20acre", 871200),
        ("50acre", 2178000),
        ("100acre", 4356000),
    ],
)
def test_acre_values_use_square_feet(
    scenario_name,
    expected_square_feet,
):
    assert LOT_SIZE_VALUES[scenario_name] == expected_square_feet


# ---------------------------------------------------------------------
# Scenario omission tests
# ---------------------------------------------------------------------

@pytest.mark.parametrize(
    "scenario_name",
    [
        "max-only/no-max",
        "min-only/no-min",
        "min-and-max",
    ],
)
def test_scenario_expected_and_actual_outputs_are_json(
    scenario_name,
    expected_output,
    actual_output,
):
    # Both fixtures must be readable JSON objects.
    assert isinstance(expected_output(scenario_name), dict)
    assert isinstance(actual_output(scenario_name), dict)


def test_no_max_and_no_min_both_omit_lot(
    actual_output,
):
    no_max = actual_output("max-only/no-max")["filter_state"]
    no_min = actual_output("min-only/no-min")["filter_state"]

    assert no_max == {}
    assert no_min == {}