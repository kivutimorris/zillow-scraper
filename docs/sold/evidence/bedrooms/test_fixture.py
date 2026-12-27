import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"

EXPECTED_FILTER_STATES = {
    "any": {},
    "1-plus": {"beds": {"min": 1}},
    "2-plus": {"beds": {"min": 2}},
    "3-plus": {"beds": {"min": 3}},
    "4-plus": {"beds": {"min": 4}},
    "5-plus": {"beds": {"min": 5}},
}

SCENARIOS = list(EXPECTED_FILTER_STATES)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def assert_same_types_and_values(expected, actual):
    assert type(actual) is type(expected), (
        f"Type mismatch: expected {type(expected).__name__}, "
        f"got {type(actual).__name__}"
    )

    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()
        for key in expected:
            assert_same_types_and_values(expected[key], actual[key])

    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for expected_item, actual_item in zip(expected, actual):
            assert_same_types_and_values(expected_item, actual_item)

    else:
        assert actual == expected


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_scenario_files_exist(scenario):
    scenario_dir = ROOT / scenario

    assert (scenario_dir / "source_url.txt").is_file()
    assert (scenario_dir / "expected_output.json").is_file()
    assert (scenario_dir / "fixture" / "actual_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_uses_sold_route(scenario):
    source = ROOT / scenario / "source_url.txt"
    url = source.read_text(encoding="utf-8-sig").strip()

    parts = urlsplit(url)

    assert parts.scheme == "https"
    assert parts.hostname in {"www.zillow.com", "zillow.com"}
    assert parts.path == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_matches_evidence_manifest(scenario):
    expected = read_json(ROOT / scenario / "expected_output.json")

    assert expected["route"] == EXPECTED_ROUTE
    assert_same_types_and_values(
        EXPECTED_FILTER_STATES[scenario],
        expected["filter_state"],
    )


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_matches_expected(scenario):
    expected = read_json(ROOT / scenario / "expected_output.json")
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert_same_types_and_values(expected, actual)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_filter_state_contains_only_bedrooms_filter(scenario):
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    filter_state = actual["filter_state"]

    if scenario == "any":
        assert "beds" not in filter_state
        assert filter_state == {}
    else:
        assert set(filter_state) == {"beds"}
        assert set(filter_state["beds"]) == {"min"}
        assert type(filter_state["beds"]["min"]) is int
        assert filter_state["beds"]["min"] == EXPECTED_FILTER_STATES[scenario]["beds"]["min"]
