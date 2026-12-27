from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from generate_outputs import (
    EXPECTED_ROUTE,
    SCENARIOS,
    SCOPED_KEYS,
    extract_scoped_output,
    read_source_url,
    validate_source_url,
)


EVIDENCE_ROOT = Path(__file__).resolve().parent


@pytest.fixture(params=list(SCENARIOS.keys()), ids=list(SCENARIOS.keys()))
def scenario(request):
    return request.param


@pytest.fixture
def scenario_dir(scenario):
    return EVIDENCE_ROOT / scenario


@pytest.fixture
def expected_output(scenario):
    return {
        "filter_state": SCENARIOS[scenario],
        "route": EXPECTED_ROUTE,
    }


@pytest.fixture
def actual_output(scenario_dir):
    actual_file = (
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert actual_file.is_file(), (
        f"Missing actual output: {actual_file}. "
        "Run generate_outputs.py first."
    )

    return json.loads(actual_file.read_text(encoding="utf-8"))


def test_source_url_exists(scenario_dir):
    source_file = scenario_dir / "source_url.txt"

    assert source_file.is_file()
    assert source_file.stat().st_size > 0


def test_source_url_is_valid(scenario, scenario_dir):
    url = read_source_url(scenario_dir)

    validate_source_url(url, scenario)


def test_source_url_uses_sold_route(scenario_dir):
    url = read_source_url(scenario_dir)

    assert urlsplit(url).path == EXPECTED_ROUTE


def test_source_url_has_one_search_query_state(scenario_dir):
    url = read_source_url(scenario_dir)

    query = parse_qs(
        urlsplit(url).query,
        keep_blank_values=True,
    )

    assert len(query.get("searchQueryState", [])) == 1


def test_expected_output_exists(scenario_dir):
    expected_file = scenario_dir / "expected_output.json"

    assert expected_file.is_file(), (
        f"Missing expected output: {expected_file}"
    )


def test_actual_output_exists(scenario_dir):
    actual_file = (
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert actual_file.is_file(), (
        f"Missing actual output: {actual_file}"
    )


def test_expected_output_matches_manifest(
    scenario_dir,
    expected_output,
):
    expected_file = scenario_dir / "expected_output.json"

    stored_expected = json.loads(
        expected_file.read_text(encoding="utf-8")
    )

    assert stored_expected == expected_output


def test_actual_output_matches_expected(
    actual_output,
    expected_output,
):
    assert actual_output == expected_output


def test_adapter_output_matches_expected(
    scenario,
    scenario_dir,
    expected_output,
):
    url = read_source_url(scenario_dir)

    adapter_output = extract_scoped_output(url, scenario)

    assert adapter_output == expected_output


def test_actual_output_contains_only_scoped_filter_keys(
    actual_output,
):
    filter_state = actual_output["filter_state"]

    assert set(filter_state).issubset(SCOPED_KEYS)


def test_actual_output_route(actual_output):
    assert actual_output["route"] == EXPECTED_ROUTE


def test_garage_checked_state(scenario, actual_output):
    filter_state = actual_output["filter_state"]

    if scenario.startswith("checked/"):
        assert filter_state.get("gar") == {"value": True}
        assert type(filter_state["gar"]["value"]) is bool
        assert filter_state["gar"]["value"] is True
    else:
        assert "gar" not in filter_state


def test_parking_spots_state_is_independent(
    scenario,
    actual_output,
):
    filter_state = actual_output["filter_state"]

    if scenario.endswith("/any"):
        assert "parks" not in filter_state
        return

    expected_minimum = int(
        scenario.split("/")[-1].replace("-plus", "")
    )

    assert filter_state["parks"] == {
        "min": expected_minimum
    }

    assert type(filter_state["parks"]["min"]) is int


def test_checked_any_has_garage_only(actual_output, scenario):
    if scenario == "checked/any":
        assert actual_output["filter_state"] == {
            "gar": {"value": True}
        }


def test_unchecked_any_has_no_scoped_filters(
    actual_output,
    scenario,
):
    if scenario == "unchecked/any":
        assert actual_output["filter_state"] == {}


def test_all_ten_scenarios_are_registered():
    assert len(SCENARIOS) == 10

    assert set(SCENARIOS) == {
        "checked/any",
        "checked/1-plus",
        "checked/2-plus",
        "checked/3-plus",
        "checked/4-plus",
        "unchecked/any",
        "unchecked/1-plus",
        "unchecked/2-plus",
        "unchecked/3-plus",
        "unchecked/4-plus",
    }


def test_checked_scenarios_have_explicit_true():
    for scenario, expected in SCENARIOS.items():
        if scenario.startswith("checked/"):
            assert expected["gar"] == {"value": True}
            assert type(expected["gar"]["value"]) is bool


def test_unchecked_scenarios_omit_garage_key():
    for scenario, expected in SCENARIOS.items():
        if scenario.startswith("unchecked/"):
            assert "gar" not in expected


def test_parking_spots_values_are_correct():
    expected_values = {
        "any": None,
        "1-plus": 1,
        "2-plus": 2,
        "3-plus": 3,
        "4-plus": 4,
    }

    for scenario, expected in SCENARIOS.items():
        parking_scenario = scenario.split("/")[-1]
        expected_minimum = expected_values[parking_scenario]

        if expected_minimum is None:
            assert "parks" not in expected
        else:
            assert expected["parks"] == {
                "min": expected_minimum
            }