import json
from urllib.parse import urlsplit

import pytest

from conftest import (
    EVIDENCE_ID,
    EXPECTED_ROUTE,
    SCENARIOS,
    STORIES_KEYS,
)


def test_scenario_directories_match_manifest(
    scenario_directories,
    scenario_names,
):
    assert scenario_directories == scenario_names


def test_source_url_is_https_zillow(source_url):
    parsed = urlsplit(source_url)

    assert parsed.scheme == "https"
    assert parsed.netloc == "www.zillow.com"


def test_source_url_has_expected_route(source_route):
    assert source_route == EXPECTED_ROUTE


def test_source_url_has_exactly_one_search_query_state(source_url):
    parsed = urlsplit(source_url)

    assert parsed.query.count("searchQueryState=") == 1


def test_expected_output_exists(scenario_dir):
    path = scenario_dir / "expected_output.json"

    assert path.is_file(), f"Missing expected output: {path}"


def test_actual_output_exists(scenario_dir):
    path = scenario_dir / "fixture" / "actual_output.json"

    assert path.is_file(), f"Missing actual output: {path}"


def test_expected_output_is_valid_json(expected_output):
    assert isinstance(expected_output, dict)


def test_actual_output_is_valid_json(actual_output):
    assert isinstance(actual_output, dict)


def test_expected_evidence_id(expected_output):
    assert expected_output["evidence_id"] == EVIDENCE_ID


def test_actual_evidence_id(actual_output):
    assert actual_output["evidence_id"] == EVIDENCE_ID


def test_expected_scenario_name(expected_output, scenario_name):
    assert expected_output["scenario"] == scenario_name


def test_actual_scenario_name(actual_output, scenario_name):
    assert actual_output["scenario"] == scenario_name


def test_expected_route(expected_output):
    assert expected_output["route"] == EXPECTED_ROUTE


def test_actual_route(actual_output):
    assert actual_output["route"] == EXPECTED_ROUTE


def test_expected_stories_state(expected_output, expected_state):
    assert expected_output["stories"] == expected_state


def test_actual_stories_state(actual_output, expected_state):
    assert actual_output["stories"] == expected_state


def test_expected_stories_keys(expected_output):
    assert set(expected_output["stories"]).issubset(STORIES_KEYS)


def test_actual_stories_keys(actual_output):
    assert set(actual_output["stories"]).issubset(STORIES_KEYS)


def test_actual_matches_expected(actual_output, expected_output):
    assert actual_output == expected_output


def test_checked_stories_value_is_boolean_true(
    scenario_name,
    actual_output,
):
    if scenario_name == "checked":
        value = actual_output["stories"]["sto"]["value"]

        assert type(value) is bool
        assert value is True


def test_unchecked_stories_key_is_omitted(
    scenario_name,
    actual_output,
):
    if scenario_name == "unchecked":
        assert "sto" not in actual_output["stories"]


def test_manifest_contains_exactly_two_scenarios():
    assert set(SCENARIOS) == {"checked", "unchecked"}
