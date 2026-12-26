import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[4]
sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

SCENARIO_KEYS = {
    "apartment-community": "fmfb",
    "controlled-access": "ca",
    "disabled-access": "disac",
    "for-rent-by-owner": "frbo",
    "income-restricted": "inc",
}

@pytest.fixture
def expected_key(scenario_dir: Path) -> str:
    return SCENARIO_KEYS[scenario_dir.name]

@pytest.fixture
def source_url(scenario_dir: Path) -> str:
    return (
        (scenario_dir / "source_url.txt")
        .read_text(encoding="utf-8-sig")
        .strip()
    )

@pytest.fixture
def source_state(source_url: str) -> dict:
    return extract_search_query_state(source_url)

def test_source_url_exists(scenario_dir):
    assert (scenario_dir / "source_url.txt").is_file()

def test_expected_output_exists(scenario_dir):
    assert (scenario_dir / "expected_output.json").is_file()

def test_actual_output_exists(scenario_dir):
    assert (scenario_dir / "fixture" / "actual_output.json").is_file()

def test_source_url_route(source_url):
    assert urlsplit(source_url).path == "/homes/for_rent/"

def test_source_url_contains_expected_flag(source_state, expected_key):
    assert source_state["filterState"][expected_key] == {"value": True}

def test_expected_output_route(expected_output):
    assert expected_output["route"] == "/homes/for_rent/"

def test_actual_output_route(actual_output):
    assert actual_output["route"] == "/homes/for_rent/"

def test_expected_output_contains_only_scenario_key(
    expected_output, expected_key
):
    assert set(expected_output["filter_state"]) == {expected_key}

def test_actual_output_contains_only_scenario_key(
    actual_output, expected_key
):
    assert set(actual_output["filter_state"]) == {expected_key}

def test_expected_flag_is_boolean_true(expected_output, expected_key):
    value = expected_output["filter_state"][expected_key]["value"]
    assert value is True
    assert type(value) is bool

def test_actual_flag_is_boolean_true(actual_output, expected_key):
    value = actual_output["filter_state"][expected_key]["value"]
    assert value is True
    assert type(value) is bool

def test_actual_output_matches_expected(expected_output, actual_output):
    assert actual_output == expected_output
