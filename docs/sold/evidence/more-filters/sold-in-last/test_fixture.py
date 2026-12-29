import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


ROOT = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[5]

sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


SCENARIOS = {
    "any": None,
    "1-day": "1",
    "7-days": "7",
    "14-days": "14",
    "30-days": "30",
    "90-days": "90",
    "6-months": "6m",
    "12-months": "12m",
    "24-months": "24m",
    "36-months": "36m",
}

ROUTE = "/homes/recently_sold/"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_source_url(scenario):
    path = ROOT / scenario / "source_url.txt"
    return path.read_text(encoding="utf-8-sig").strip()


def expected_filter_state(value):
    if value is None:
        return {}

    return {
        "doz": {
            "value": value,
        }
    }


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_file_exists(scenario):
    assert (ROOT / scenario / "source_url.txt").is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_exists(scenario):
    assert (ROOT / scenario / "expected_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_exists(scenario):
    assert (ROOT / scenario / "fixture" / "actual_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_is_valid_sold_route(scenario):
    url = read_source_url(scenario)
    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.hostname == "www.zillow.com"
    assert parsed.path == ROUTE


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_has_exactly_one_search_query_state(scenario):
    url = read_source_url(scenario)
    query = parse_qs(urlsplit(url).query, keep_blank_values=True)

    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("scenario,value", SCENARIOS.items())
def test_adapter_extracts_expected_filter_state(scenario, value):
    url = read_source_url(scenario)
    state = extract_search_query_state(url)

    assert isinstance(state, dict)

    filter_state = state.get("filterState", {})
    assert isinstance(filter_state, dict)

    actual_scoped = {}

    if "doz" in filter_state:
        actual_scoped["doz"] = filter_state["doz"]

    assert actual_scoped == expected_filter_state(value)


@pytest.mark.parametrize("scenario,value", SCENARIOS.items())
def test_expected_output_matches_observed_scenario(scenario, value):
    expected = read_json(
        ROOT / scenario / "expected_output.json"
    )

    assert expected == {
        "route": ROUTE,
        "filter_state": expected_filter_state(value),
    }


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_matches_expected_output(scenario):
    expected = read_json(
        ROOT / scenario / "expected_output.json"
    )
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert actual == expected


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_has_only_scoped_filter_keys(scenario):
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert actual["route"] == ROUTE
    assert set(actual["filter_state"]).issubset({"doz"})


@pytest.mark.parametrize("scenario,value", SCENARIOS.items())
def test_actual_doz_value_and_type(scenario, value):
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    filter_state = actual["filter_state"]

    if value is None:
        assert "doz" not in filter_state
    else:
        assert filter_state["doz"] == {"value": value}
        assert isinstance(filter_state["doz"]["value"], str)
