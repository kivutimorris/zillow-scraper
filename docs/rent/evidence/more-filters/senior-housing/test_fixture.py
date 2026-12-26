import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from generate_outputs import (
    EXPECTED_ROUTE,
    FILTER_KEY,
    SCENARIO_EXPECTATIONS,
    extract_scoped_output,
)

ROOT = Path(__file__).resolve().parent

SCENARIOS = [
    ("include", None),
    ("dont-show", "e"),
    ("only-show", "o"),
]

def load_json(path):
    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)

@pytest.mark.parametrize("scenario_name, expected_value", SCENARIOS)
def test_required_files_exist(scenario_name, expected_value):
    scenario_dir = ROOT / scenario_name

    assert (scenario_dir / "source_url.txt").is_file()
    assert (scenario_dir / "expected_output.json").is_file()
    assert (scenario_dir / "fixture" / "actual_output.json").is_file()

@pytest.mark.parametrize("scenario_name, expected_value", SCENARIOS)
def test_source_url_uses_expected_route(scenario_name, expected_value):
    source_url = (
        (ROOT / scenario_name / "source_url.txt")
        .read_text(encoding="utf-8-sig")
        .strip()
    )
    parsed = urlsplit(source_url)

    assert parsed.scheme == "https"
    assert parsed.hostname in {"www.zillow.com", "zillow.com"}
    assert parsed.path == EXPECTED_ROUTE
    assert parsed.query

@pytest.mark.parametrize("scenario_name, expected_value", SCENARIOS)
def test_source_extracts_to_expected_output(scenario_name, expected_value):
    source_url = (
        (ROOT / scenario_name / "source_url.txt")
        .read_text(encoding="utf-8-sig")
        .strip()
    )
    extracted = extract_scoped_output(source_url, scenario_name)
    expected = load_json(ROOT / scenario_name / "expected_output.json")

    assert extracted == expected

@pytest.mark.parametrize("scenario_name, expected_value", SCENARIOS)
def test_actual_output_matches_expected(scenario_name, expected_value):
    expected = load_json(ROOT / scenario_name / "expected_output.json")
    actual = load_json(
        ROOT / scenario_name / "fixture" / "actual_output.json"
    )

    assert actual == expected

@pytest.mark.parametrize("scenario_name, expected_value", SCENARIOS)
def test_output_route_is_correct(scenario_name, expected_value):
    actual = load_json(
        ROOT / scenario_name / "fixture" / "actual_output.json"
    )

    assert actual["route"] == EXPECTED_ROUTE

@pytest.mark.parametrize("scenario_name, expected_value", SCENARIOS)
def test_only_senior_housing_key_is_in_scoped_output(
    scenario_name, expected_value
):
    actual = load_json(
        ROOT / scenario_name / "fixture" / "actual_output.json"
    )

    assert set(actual["filter_state"].keys()).issubset({FILTER_KEY})

def test_include_omits_senior_housing_key():
    actual = load_json(ROOT / "include" / "fixture" / "actual_output.json")

    assert FILTER_KEY not in actual["filter_state"]
    assert actual["filter_state"] == {}

@pytest.mark.parametrize(
    "scenario_name, expected_value",
    [
        ("dont-show", "e"),
        ("only-show", "o"),
    ],
)
def test_senior_housing_values_are_exact_strings(
    scenario_name, expected_value
):
    actual = load_json(
        ROOT / scenario_name / "fixture" / "actual_output.json"
    )
    captured_value = actual["filter_state"][FILTER_KEY]["value"]

    assert captured_value == expected_value
    assert isinstance(captured_value, str)
    assert not isinstance(captured_value, bool)

def test_scenario_expectations_are_exact():
    assert SCENARIO_EXPECTATIONS == {
        "include": None,
        "dont-show": "e",
        "only-show": "o",
    }
