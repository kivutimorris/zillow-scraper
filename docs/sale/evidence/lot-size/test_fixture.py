"""Tests for Sale Lot Size URL-state evidence."""

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

VALUES = (
    1000,
    2000,
    3000,
    4000,
    5000,
    7500,
    10890,
    21780,
    43560,
    87120,
    217800,
    435600,
    871200,
    2178000,
    4356000,
)

SCENARIOS = {
    **{
        f"min-only/{value}": {"min": value}
        for value in VALUES
    },
    "min-only/no-min": None,

    **{
        f"max-only/{value}": {"max": value}
        for value in VALUES
    },
    "max-only/no-max": None,

    "min-and-max/1000-to-4356000": {
        "min": 1000,
        "max": 4356000,
    },
    "min-and-max/10890-to-21780": {
        "min": 10890,
        "max": 21780,
    },
    "min-and-max/5000-to-43560": {
        "min": 5000,
        "max": 43560,
    },
    "min-and-max/5000-to-4356000": {
        "min": 5000,
        "max": 4356000,
    },
}


def scenario_dir(name):
    return ROOT / name


def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8")
    )


def read_source_url(name):
    return (
        scenario_dir(name) / "source_url.txt"
    ).read_text(
        encoding="utf-8"
    ).strip()


def source_state(name):
    url = read_source_url(name)

    query = parse_qs(
        urlsplit(url).query,
        keep_blank_values=True,
    )

    values = query.get("searchQueryState", [])

    assert len(values) == 1

    state = json.loads(values[0])

    assert isinstance(state, dict)

    return state


def assert_lot_state(state, expected):
    filters = state.get("filterState")

    assert isinstance(filters, dict)

    if expected is None:
        assert "lot" not in filters
    else:
        assert filters.get("lot") == expected


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_url_exists(name):
    assert (
        scenario_dir(name) / "source_url.txt"
    ).is_file()


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_url_uses_sale_route(name):
    parts = urlsplit(read_source_url(name))

    assert parts.scheme == "https"

    assert parts.netloc.lower() in {
        "www.zillow.com",
        "zillow.com",
    }

    assert parts.path == EXPECTED_ROUTE


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_contains_one_search_query_state(name):
    query = parse_qs(
        urlsplit(read_source_url(name)).query,
        keep_blank_values=True,
    )

    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_lot_size_state(name):
    assert_lot_state(
        source_state(name),
        SCENARIOS[name],
    )


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_output_exists(name):
    assert (
        scenario_dir(name) / "expected_output.json"
    ).is_file()


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_output_preserves_source_state(name):
    expected = read_json(
        scenario_dir(name) / "expected_output.json"
    )

    assert expected["route"] == EXPECTED_ROUTE

    assert (
        expected["search_query_state"]
        == source_state(name)
    )


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_output_lot_state(name):
    expected = read_json(
        scenario_dir(name) / "expected_output.json"
    )

    assert_lot_state(
        expected["search_query_state"],
        SCENARIOS[name],
    )


@pytest.mark.parametrize("name", SCENARIOS)
def test_actual_output_exists(name):
    path = (
        scenario_dir(name)
        / "fixture"
        / "actual_output.json"
    )

    assert path.is_file()


@pytest.mark.parametrize("name", SCENARIOS)
def test_actual_output_matches_expected(name):
    expected = read_json(
        scenario_dir(name) / "expected_output.json"
    )

    actual = read_json(
        scenario_dir(name)
        / "fixture"
        / "actual_output.json"
    )

    assert actual == expected


@pytest.mark.parametrize("name", SCENARIOS)
def test_actual_output_lot_state(name):
    actual = read_json(
        scenario_dir(name)
        / "fixture"
        / "actual_output.json"
    )

    assert_lot_state(
        actual["search_query_state"],
        SCENARIOS[name],
    )
