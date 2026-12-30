"""Tests for Sale Basement URL-state evidence."""

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "unchecked": {},
    "checked/finished": {
        "hbas": {"value": True},
        "basf": {"value": True},
    },
    "checked/unfinished": {
        "hbas": {"value": True},
        "basu": {"value": True},
    },
    "checked/checked-and-unchecked": {
        "hbas": {"value": True},
        "basf": {"value": True},
        "basu": {"value": True},
    },
}


def scenario_dir(folder):
    return ROOT / folder


def read_json(path):
    assert path.is_file(), f"Missing JSON file: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(folder):
    path = scenario_dir(folder) / "source_url.txt"

    assert path.is_file(), f"Missing source URL: {path}"

    url = path.read_text(encoding="utf-8").strip()
    assert url, f"Empty source URL: {path}"

    return url


def source_parts(folder):
    return urlsplit(read_source_url(folder))


def source_state(folder):
    query = parse_qs(
        source_parts(folder).query,
        keep_blank_values=True,
    )

    values = query.get("searchQueryState", [])

    assert len(values) == 1, (
        f"{folder}: Expected exactly one searchQueryState."
    )

    state = json.loads(values[0])

    assert isinstance(state, dict)

    return state


def expected_output(folder):
    return read_json(
        scenario_dir(folder) / "expected_output.json"
    )


def actual_output(folder):
    return read_json(
        scenario_dir(folder)
        / "fixture"
        / "actual_output.json"
    )


def assert_basement_state(state, expected, folder):
    filters = state.get("filterState")

    assert isinstance(filters, dict), (
        f"{folder}: filterState must be an object."
    )

    for key in ("hbas", "basf", "basu"):
        if key in expected:
            assert key in filters, (
                f"{folder}: Expected {key} to be present."
            )
            assert filters[key] == expected[key], (
                f"{folder}: Incorrect {key} value."
            )
        else:
            assert key not in filters, (
                f"{folder}: Expected {key} to be omitted, "
                f"got {filters[key]!r}."
            )


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_url_exists(folder):
    assert (
        scenario_dir(folder) / "source_url.txt"
    ).is_file()


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_url_uses_https_and_zillow_host(folder):
    parts = source_parts(folder)

    assert parts.scheme == "https"
    assert parts.hostname is not None
    assert (
        parts.hostname == "zillow.com"
        or parts.hostname.endswith(".zillow.com")
    )


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_url_uses_sale_route(folder):
    assert source_parts(folder).path == EXPECTED_ROUTE


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_contains_one_search_query_state(folder):
    query = parse_qs(
        source_parts(folder).query,
        keep_blank_values=True,
    )

    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("folder", SCENARIOS)
def test_source_basement_state(folder):
    assert_basement_state(
        source_state(folder),
        SCENARIOS[folder],
        folder,
    )


@pytest.mark.parametrize("folder", SCENARIOS)
def test_expected_output_exists(folder):
    assert (
        scenario_dir(folder) / "expected_output.json"
    ).is_file()


@pytest.mark.parametrize("folder", SCENARIOS)
def test_expected_output_matches_source(folder):
    output = expected_output(folder)

    assert output["route"] == source_parts(folder).path
    assert output["search_query_state"] == source_state(folder)


@pytest.mark.parametrize("folder", SCENARIOS)
def test_expected_basement_state(folder):
    output = expected_output(folder)

    assert_basement_state(
        output["search_query_state"],
        SCENARIOS[folder],
        folder,
    )


@pytest.mark.parametrize("folder", SCENARIOS)
def test_actual_output_exists(folder):
    path = (
        scenario_dir(folder)
        / "fixture"
        / "actual_output.json"
    )

    assert path.is_file(), f"Missing actual output: {path}"


@pytest.mark.parametrize("folder", SCENARIOS)
def test_actual_output_matches_expected(folder):
    assert actual_output(folder) == expected_output(folder)


@pytest.mark.parametrize("folder", SCENARIOS)
def test_actual_basement_state(folder):
    output = actual_output(folder)

    assert_basement_state(
        output["search_query_state"],
        SCENARIOS[folder],
        folder,
    )