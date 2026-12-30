from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from filter.functions.url_state_adapter import extract_search_query_state


ROOT = Path(__file__).resolve().parent

SCENARIOS = {
    "include": None,
    "dont-show": "e",
    "only-show": "o",
}

EXPECTED_ROUTE = "/homes/for_sale/"


def read_source(name: str) -> str:
    path = ROOT / name / "source_url.txt"
    assert path.is_file(), f"Missing source URL: {path}"

    source_url = path.read_text(encoding="utf-8").strip()
    assert source_url, f"Empty source URL: {path}"
    return source_url


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing JSON file: {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"Expected JSON object: {path}"
    return data


def assert_scenario_filter(name: str, state: dict) -> None:
    filters = state.get("filterState", {})
    assert isinstance(filters, dict)

    expected_value = SCENARIOS[name]

    if expected_value is None:
        assert "55plus" not in filters
    else:
        assert filters.get("55plus") == {"value": expected_value}


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_url_is_valid_sale_url(name: str) -> None:
    source_url = read_source(name)
    parsed = urlparse(source_url)

    assert parsed.scheme in {"http", "https"}
    assert parsed.netloc.lower() in {"www.zillow.com", "zillow.com"}
    assert parsed.path == EXPECTED_ROUTE

    query = parse_qs(parsed.query, strict_parsing=True)
    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_filter_state(name: str) -> None:
    state = extract_search_query_state(read_source(name))
    assert_scenario_filter(name, state)


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_output_exists(name: str) -> None:
    path = ROOT / name / "expected_output.json"
    read_json(path)


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_output_matches_source(name: str) -> None:
    source_state = extract_search_query_state(read_source(name))
    expected = read_json(ROOT / name / "expected_output.json")

    assert expected == source_state
    assert_scenario_filter(name, expected)


@pytest.mark.parametrize("name", SCENARIOS)
def test_actual_output_exists(name: str) -> None:
    path = ROOT / name / "fixture" / "actual_output.json"
    read_json(path)


@pytest.mark.parametrize("name", SCENARIOS)
def test_actual_output_matches_expected(name: str) -> None:
    expected = read_json(ROOT / name / "expected_output.json")
    actual = read_json(ROOT / name / "fixture" / "actual_output.json")

    assert actual == expected
    assert_scenario_filter(name, actual)


@pytest.mark.parametrize("name", SCENARIOS)
def test_adapter_output_matches_expected(name: str) -> None:
    adapter_output = extract_search_query_state(read_source(name))
    expected = read_json(ROOT / name / "expected_output.json")

    assert adapter_output == expected


def test_all_scenarios_use_same_geographic_state() -> None:
    states = {
        name: extract_search_query_state(read_source(name))
        for name in SCENARIOS
    }

    reference = states["include"]

    for name, state in states.items():
        assert state.get("mapBounds") == reference.get("mapBounds"), name
        assert state.get("mapZoom") == reference.get("mapZoom"), name
        assert state.get("isMapVisible") == reference.get("isMapVisible"), name
        assert state.get("usersSearchTerm") == reference.get("usersSearchTerm"), name