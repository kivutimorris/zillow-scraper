from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

from create_expected_outputs import (
    DESTINATION,
    SCENARIOS,
    extract_source_state,
    read_source_url,
    validate_commute_state,
)


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing JSON file: {path}"

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, dict), f"Expected JSON object: {path}"
    return data


def commute_projection(state: dict) -> dict:
    filter_state = state.get("filterState")

    assert isinstance(filter_state, dict), "filterState missing or invalid"

    result = {}

    for key in ("comDest", "comMax", "comMode", "comTime"):
        entry = filter_state.get(key)

        if entry is None:
            result[key] = None
        else:
            assert isinstance(entry, dict), f"{key} must be an object"
            assert "value" in entry, f"{key} is missing value"
            result[key] = entry["value"]

    return result


def assert_commute_state(state: dict, expected: dict, scenario: str):
    actual = commute_projection(state)

    for key, expected_value in expected.items():
        assert actual[key] == expected_value, (
            f"{scenario}: {key} expected {expected_value!r}, "
            f"got {actual[key]!r}"
        )

        if expected_value is None:
            filter_state = state["filterState"]
            assert key not in filter_state, (
                f"{scenario}: {key} should be omitted, "
                f"not explicitly set to null or another value."
            )

    assert state.get("commuteLat") == pytest.approx(40.95594)
    assert state.get("commuteLng") == pytest.approx(-81.46489)


@pytest.mark.parametrize(
    "scenario,expected",
    SCENARIOS.items(),
)
def test_source_url_exists_and_is_valid(scenario, expected):
    source_url = read_source_url(scenario)

    parsed = urlparse(source_url)

    assert parsed.scheme in {"http", "https"}
    assert parsed.netloc.lower() in {"www.zillow.com", "zillow.com"}
    assert parsed.path.rstrip("/") == "/homes/for_sale"

    params = parse_qs(parsed.query, keep_blank_values=True)

    assert len(params.get("searchQueryState", [])) == 1

    state = extract_source_state(source_url)
    validate_commute_state(state, expected, scenario)


@pytest.mark.parametrize(
    "scenario,expected",
    SCENARIOS.items(),
)
def test_expected_output_exists_and_matches_source(scenario, expected):
    source_state = extract_source_state(read_source_url(scenario))

    expected_path = ROOT / scenario / "expected_output.json"
    expected_state = read_json(expected_path)

    assert_commute_state(source_state, expected, scenario)
    assert_commute_state(expected_state, expected, scenario)

    assert commute_projection(expected_state) == commute_projection(
        source_state
    )

    assert expected_state["commuteLat"] == pytest.approx(
        source_state["commuteLat"]
    )
    assert expected_state["commuteLng"] == pytest.approx(
        source_state["commuteLng"]
    )


@pytest.mark.parametrize(
    "scenario,expected",
    SCENARIOS.items(),
)
def test_actual_output_exists_and_matches_expected(scenario, expected):
    expected_path = ROOT / scenario / "expected_output.json"
    actual_path = ROOT / scenario / "fixture" / "actual_output.json"

    expected_state = read_json(expected_path)
    actual_state = read_json(actual_path)

    assert_commute_state(expected_state, expected, scenario)
    assert_commute_state(actual_state, expected, scenario)

    assert commute_projection(actual_state) == commute_projection(
        expected_state
    )

    assert actual_state["commuteLat"] == pytest.approx(
        expected_state["commuteLat"]
    )
    assert actual_state["commuteLng"] == pytest.approx(
        expected_state["commuteLng"]
    )


@pytest.mark.parametrize(
    "scenario,expected",
    SCENARIOS.items(),
)
def test_adapter_output_matches_expected(scenario, expected):
    source_url = read_source_url(scenario)

    adapter_state = extract_search_query_state(source_url)
    expected_state = read_json(
        ROOT / scenario / "expected_output.json"
    )

    assert isinstance(adapter_state, dict)

    assert_commute_state(adapter_state, expected, scenario)

    assert commute_projection(adapter_state) == commute_projection(
        expected_state
    )

    assert adapter_state["commuteLat"] == pytest.approx(
        expected_state["commuteLat"]
    )
    assert adapter_state["commuteLng"] == pytest.approx(
        expected_state["commuteLng"]
    )


def test_all_13_scenarios_are_present():
    assert len(SCENARIOS) == 13

    for scenario in SCENARIOS:
        assert (ROOT / scenario / "source_url.txt").is_file()


def test_shared_state_is_consistent():
    states = [
        extract_source_state(read_source_url(scenario))
        for scenario in SCENARIOS
    ]

    shared_keys = (
        "pagination",
        "isMapVisible",
        "usersSearchTerm",
        "isListVisible",
        "listPriceActive",
    )

    baseline = states[0]

    for state in states[1:]:
        for key in shared_keys:
            assert state.get(key) == baseline.get(key), (
                f"Shared state differs for {key}"
            )


def test_commute_coordinates_are_consistent():
    states = [
        extract_source_state(read_source_url(scenario))
        for scenario in SCENARIOS
    ]

    coordinates = {
        (state.get("commuteLat"), state.get("commuteLng"))
        for state in states
    }

    assert len(coordinates) == 1
    assert next(iter(coordinates)) == pytest.approx(
        (40.95594, -81.46489)
    )


def test_commute_keys_are_not_duplicated_as_top_level_state():
    states = [
        extract_source_state(read_source_url(scenario))
        for scenario in SCENARIOS
    ]

    for state in states:
        filter_state = state.get("filterState", {})

        for key in ("comDest", "comMax", "comMode", "comTime"):
            assert key not in state
            assert key not in state.get("filterState", {}) or isinstance(
                filter_state[key], dict
            )

        assert "commuteLat" in state
        assert "commuteLng" in state


def test_scenario_paths_are_unique():
    paths = list(SCENARIOS)

    assert len(paths) == len(set(paths))

def test_map_bounds_are_valid_for_all_scenarios():
    required_keys = {"west", "east", "south", "north"}

    for scenario in SCENARIOS:
        state = extract_source_state(read_source_url(scenario))
        bounds = state.get("mapBounds")

        assert isinstance(bounds, dict), (
            f"{scenario}: mapBounds must be an object"
        )

        assert required_keys.issubset(bounds), (
            f"{scenario}: mapBounds is missing required coordinates"
        )

        assert bounds["west"] < bounds["east"], (
            f"{scenario}: invalid west/east boundaries"
        )

        assert bounds["south"] < bounds["north"], (
            f"{scenario}: invalid south/north boundaries"
        )