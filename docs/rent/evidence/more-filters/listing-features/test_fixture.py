import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from filter.functions.url_state_adapter import extract_search_query_state
from generate_outputs import (
    ALLOWED_KEYS,
    ROUTE,
    SCENARIOS,
    extract_scoped_output,
    load_json,
)

ROOT = Path(__file__).resolve().parent


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_required_evidence_files_exist(scenario, expected_state):
    scenario_dir = ROOT / scenario

    assert (scenario_dir / "source_url.txt").is_file()
    assert (scenario_dir / "expected_output.json").is_file()
    assert (scenario_dir / "fixture" / "actual_output.json").is_file()


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_source_url_uses_https_zillow_and_expected_route(
    scenario, expected_state
):
    url = (ROOT / scenario / "source_url.txt").read_text(
        encoding="utf-8-sig"
    ).strip()

    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.hostname in {"www.zillow.com", "zillow.com"}
    assert parsed.path == ROUTE
    assert parsed.query


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_source_url_filter_state_matches_scenario(
    scenario, expected_state
):
    url = (ROOT / scenario / "source_url.txt").read_text(
        encoding="utf-8-sig"
    ).strip()

    state = extract_search_query_state(url)

    assert isinstance(state, dict)
    assert isinstance(state.get("filterState"), dict)

    captured = {
        key: state["filterState"][key]
        for key in ALLOWED_KEYS
        if key in state["filterState"]
    }

    assert captured == expected_state


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_source_extracts_to_expected_output(scenario, expected_state):
    url = (ROOT / scenario / "source_url.txt").read_text(
        encoding="utf-8-sig"
    ).strip()

    extracted = extract_scoped_output(url, scenario)
    expected = load_json(ROOT / scenario / "expected_output.json")

    assert extracted == expected


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_expected_output_matches_scenario(scenario, expected_state):
    expected = load_json(ROOT / scenario / "expected_output.json")

    assert expected == {
        "route": ROUTE,
        "filter_state": expected_state,
    }


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_actual_output_matches_expected(scenario, expected_state):
    scenario_dir = ROOT / scenario

    expected = load_json(scenario_dir / "expected_output.json")
    actual = load_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert actual == expected


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_actual_output_uses_expected_route(scenario, expected_state):
    actual = load_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert actual["route"] == ROUTE


@pytest.mark.parametrize("scenario, expected_state", SCENARIOS.items())
def test_actual_output_contains_only_confirmed_keys(
    scenario, expected_state
):
    actual = load_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert set(actual["filter_state"]).issubset(ALLOWED_KEYS)


def test_both_checked_scenario_contains_both_keys():
    actual = load_json(
        ROOT / "both-checked" / "fixture" / "actual_output.json"
    )

    assert actual["filter_state"] == {
        "app": {"value": True},
        "ita": {"value": True},
    }


def test_applications_checked_tour_unchecked_omits_ita():
    actual = load_json(
        ROOT
        / "applications-checked-tour-unchecked"
        / "fixture"
        / "actual_output.json"
    )

    assert actual["filter_state"] == {
        "app": {"value": True},
    }
    assert "ita" not in actual["filter_state"]


@pytest.mark.parametrize(
    "scenario, omitted_key",
    [
        ("accept-applications-unchecked", "app"),
        ("tour-scheduling-unchecked", "ita"),
    ],
)
def test_unchecked_scenarios_omit_their_keys(scenario, omitted_key):
    actual = load_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert omitted_key not in actual["filter_state"]