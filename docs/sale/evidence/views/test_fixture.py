from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[3]

if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/for_sale/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

VIEW_KEYS = {"cityv", "mouv", "parkv", "watv"}

SCENARIOS = {
    "city": {"cityv"},
    "mountain": {"mouv"},
    "park": {"parkv"},
    "water": {"watv"},
    "combinations/city+mountain": {"cityv", "mouv"},
    "combinations/city+park": {"cityv", "parkv"},
    "combinations/city+water": {"cityv", "watv"},
    "combinations/mountain+park": {"mouv", "parkv"},
    "combinations/mountain+water": {"mouv", "watv"},
    "combinations/park+water": {"parkv", "watv"},
    "combinations/city+mountain+park": {"cityv", "mouv", "parkv"},
    "combinations/city+mountain+water": {"cityv", "mouv", "watv"},
    "combinations/city+park+water": {"cityv", "parkv", "watv"},
    "combinations/mountain+park+water": {"mouv", "parkv", "watv"},
    "combinations/city+mountain+park+water": {
        "cityv", "mouv", "parkv", "watv"
    },
}

SHARED_STATE_KEYS = {
    "pagination",
    "isMapVisible",
    "mapBounds",
    "mapZoom",
    "usersSearchTerm",
    "isListVisible",
    "listPriceActive",
    "sort",
}


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing JSON file: {path}"

    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"Expected JSON object: {path}"

    return data


def read_source_url(scenario: str) -> str:
    source_path = ROOT / scenario / "source_url.txt"

    assert source_path.is_file(), f"Missing source URL: {source_path}"

    url = source_path.read_text(encoding="utf-8").strip()
    assert url, f"Empty source URL: {source_path}"

    return url


def extract_source_state(url: str) -> dict:
    parsed = urlsplit(url)

    assert parsed.scheme in {"http", "https"}
    assert parsed.hostname in ALLOWED_HOSTS
    assert parsed.path == EXPECTED_ROUTE

    params = parse_qs(parsed.query, keep_blank_values=True)
    values = params.get("searchQueryState", [])

    assert len(values) == 1

    state = json.loads(values[0])
    assert isinstance(state, dict)

    return state


def assert_view_state(
    state: dict,
    selected_keys: set[str],
    scenario: str,
):
    filter_state = state.get("filterState")

    assert isinstance(filter_state, dict), (
        f"{scenario}: filterState missing or invalid"
    )

    for key in VIEW_KEYS:
        if key in selected_keys:
            assert filter_state.get(key) == {"value": True}, (
                f"{scenario}: expected {key}={{'value': True}}, "
                f"got {filter_state.get(key)!r}"
            )
        else:
            assert key not in filter_state, (
                f"{scenario}: unselected key {key} should be omitted"
            )


@pytest.mark.parametrize(
    "scenario,selected_keys",
    SCENARIOS.items(),
)
def test_source_url_exists_and_is_valid(scenario, selected_keys):
    url = read_source_url(scenario)
    state = extract_source_state(url)

    assert_view_state(state, selected_keys, scenario)


@pytest.mark.parametrize(
    "scenario,selected_keys",
    SCENARIOS.items(),
)
def test_expected_output_exists_and_matches_source(
    scenario,
    selected_keys,
):
    source_state = extract_source_state(read_source_url(scenario))

    expected_path = ROOT / scenario / "expected_output.json"
    expected_state = read_json(expected_path)

    assert expected_state == source_state
    assert_view_state(expected_state, selected_keys, scenario)


@pytest.mark.parametrize(
    "scenario,selected_keys",
    SCENARIOS.items(),
)
def test_actual_output_exists_and_matches_expected(
    scenario,
    selected_keys,
):
    expected_path = ROOT / scenario / "expected_output.json"
    actual_path = ROOT / scenario / "fixture" / "actual_output.json"

    expected_state = read_json(expected_path)
    actual_state = read_json(actual_path)

    assert actual_state == expected_state
    assert_view_state(actual_state, selected_keys, scenario)


@pytest.mark.parametrize(
    "scenario,selected_keys",
    SCENARIOS.items(),
)
def test_adapter_output_matches_expected(
    scenario,
    selected_keys,
):
    source_url = read_source_url(scenario)
    expected_state = read_json(
        ROOT / scenario / "expected_output.json"
    )

    adapter_state = extract_search_query_state(source_url)

    assert adapter_state == expected_state
    assert_view_state(adapter_state, selected_keys, scenario)


def test_all_non_empty_view_combinations_are_documented():
    expected_combinations = set()

    keys = sorted(VIEW_KEYS)

    for size in range(1, len(keys) + 1):
        for combination in combinations(keys, size):
            expected_combinations.add(frozenset(combination))

    documented_combinations = {
        frozenset(selected_keys)
        for selected_keys in SCENARIOS.values()
    }

    assert documented_combinations == expected_combinations
    assert len(SCENARIOS) == 15


def test_shared_geographic_and_map_state_is_consistent():
    states = [
        extract_source_state(read_source_url(scenario))
        for scenario in SCENARIOS
    ]

    common_keys = set.intersection(
        *(set(state.keys()) for state in states)
    )

    keys_to_compare = SHARED_STATE_KEYS.intersection(common_keys)

    assert keys_to_compare, "No shared state keys were found"

    baseline = states[0]

    for scenario, state in zip(SCENARIOS, states):
        for key in keys_to_compare:
            assert state[key] == baseline[key], (
                f"{scenario}: shared state {key!r} differs from "
                "the first scenario"
            )


def test_each_scenario_has_the_expected_number_of_selected_views():
    for scenario, selected_keys in SCENARIOS.items():
        state = extract_source_state(read_source_url(scenario))
        filter_state = state["filterState"]

        actual_selected = {
            key
            for key in VIEW_KEYS
            if key in filter_state
        }

        assert actual_selected == selected_keys
        assert len(actual_selected) >= 1
        assert len(actual_selected) <= 4


def test_no_scenario_has_duplicate_view_definitions():
    combinations_found = [
        frozenset(selected_keys)
        for selected_keys in SCENARIOS.values()
    ]

    assert len(combinations_found) == len(set(combinations_found))