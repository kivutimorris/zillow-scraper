import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "no-selection": None,
    "579-or-below": "CS579_AND_BELOW",
    "580-619": "CS580_619",
    "620-659": "CS620_659",
    "660-719": "CS660_719",
    "720-and-above": "CS720_AND_ABOVE",
}

SCENARIO_NAMES = list(SCENARIOS)


def scenario_dir(name):
    return EVIDENCE_DIR / name


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(name):
    return (
        scenario_dir(name) / "source_url.txt"
    ).read_text(encoding="utf-8").strip()


def read_expected(name):
    return read_json(
        scenario_dir(name) / "expected_output.json"
    )


def read_actual(name):
    return read_json(
        scenario_dir(name) / "fixture" / "actual_output.json"
    )


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_exists(scenario):
    path = scenario_dir(scenario) / "source_url.txt"
    assert path.is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_uses_sale_route(scenario):
    parts = urlsplit(read_source_url(scenario))

    assert parts.scheme == "https"
    assert parts.netloc.lower() in {
        "www.zillow.com",
        "zillow.com",
    }
    assert parts.path == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_credit_score_state(scenario):
    url = read_source_url(scenario)
    query = parse_qs(urlsplit(url).query)

    assert "searchQueryState" in query

    search_state = json.loads(query["searchQueryState"][0])
    filter_state = search_state.get("filterState", {})

    expected_value = SCENARIOS[scenario]

    if expected_value is None:
        assert "mccs" not in filter_state
    else:
        assert filter_state["mccs"] == {
            "value": expected_value
        }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_exists(scenario):
    path = scenario_dir(scenario) / "expected_output.json"
    assert path.is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_contains_only_credit_score_state(scenario):
    expected_value = SCENARIOS[scenario]

    expected_filter_state = (
        {}
        if expected_value is None
        else {"mccs": {"value": expected_value}}
    )

    assert read_expected(scenario) == {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state,
    }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_exists(scenario):
    path = (
        scenario_dir(scenario)
        / "fixture"
        / "actual_output.json"
    )
    assert path.is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_matches_expected(scenario):
    assert read_actual(scenario) == read_expected(scenario)


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_contains_only_credit_score_state(scenario):
    expected_value = SCENARIOS[scenario]

    expected_filter_state = (
        {}
        if expected_value is None
        else {"mccs": {"value": expected_value}}
    )

    actual = read_actual(scenario)

    assert actual == {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state,
    }