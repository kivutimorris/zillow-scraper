from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import json

import pytest

ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "max-only": {"max": 2023},
    "min-only": {"min": 2003},
    "min-and-max": {"min": 2003, "max": 2023},
}


def read_json(path):
    assert path.is_file(), f"Missing JSON file: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(folder):
    path = ROOT / folder / "source_url.txt"
    assert path.is_file(), f"Missing source URL: {path}"
    return path.read_text(encoding="utf-8").strip()


def source_parts(folder):
    return urlsplit(read_source_url(folder))


def source_state(folder):
    parts = source_parts(folder)
    query = parse_qs(parts.query, keep_blank_values=True)
    values = query.get("searchQueryState", [])

    assert len(values) == 1, (
        f"{folder}: Expected exactly one searchQueryState parameter."
    )

    state = json.loads(values[0])
    assert isinstance(state, dict)
    return state


def expected_output(folder):
    return read_json(ROOT / folder / "expected_output.json")


def actual_output(folder):
    return read_json(
        ROOT / folder / "fixture" / "actual_output.json"
    )


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_url_uses_https(folder):
    assert source_parts(folder).scheme == "https"


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_url_uses_zillow_host(folder):
    hostname = source_parts(folder).hostname
    assert hostname is not None
    assert (
        hostname == "zillow.com"
        or hostname.endswith(".zillow.com")
    )


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_url_uses_sale_route(folder):
    assert source_parts(folder).path == EXPECTED_ROUTE


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_has_search_query_state(folder):
    assert isinstance(source_state(folder), dict)


@pytest.mark.parametrize("folder, expected_built", SCENARIOS.items())
def test_source_year_built_state(folder, expected_built):
    state = source_state(folder)
    assert state.get("filterState", {}).get("built") == expected_built


@pytest.mark.parametrize("folder", SCENARIOS)
def test_expected_output_exists(folder):
    path = ROOT / folder / "expected_output.json"
    assert path.is_file(), f"Missing expected output: {path}"


@pytest.mark.parametrize("folder", SCENARIOS)
def test_expected_route_matches_source(folder):
    output = expected_output(folder)
    assert output["route"] == source_parts(folder).path


@pytest.mark.parametrize("folder", SCENARIOS)
def test_expected_state_matches_source(folder):
    output = expected_output(folder)
    assert output["search_query_state"] == source_state(folder)


@pytest.mark.parametrize("folder, expected_built", SCENARIOS.items())
def test_expected_year_built_state(folder, expected_built):
    output = expected_output(folder)
    state = output["search_query_state"]
    assert state.get("filterState", {}).get("built") == expected_built


@pytest.mark.parametrize("folder", SCENARIOS)
def test_actual_output_exists(folder):
    path = ROOT / folder / "fixture" / "actual_output.json"
    assert path.is_file(), f"Missing actual output: {path}"


@pytest.mark.parametrize("folder", SCENARIOS)
def test_actual_output_matches_expected(folder):
    assert actual_output(folder) == expected_output(folder)


@pytest.mark.parametrize("folder, expected_built", SCENARIOS.items())
def test_actual_year_built_state(folder, expected_built):
    output = actual_output(folder)
    state = output["search_query_state"]
    assert state.get("filterState", {}).get("built") == expected_built