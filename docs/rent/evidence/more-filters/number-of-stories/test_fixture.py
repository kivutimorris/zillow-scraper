import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from generate_outputs import extract_story_state, read_source_url

ROOT = Path(__file__).resolve().parent

SCENARIOS = [
    "single-story-only",
    "single-story-unchecked",
]

def load_json(path):
    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)

@pytest.fixture(params=SCENARIOS, ids=SCENARIOS)
def scenario(request):
    path = ROOT / request.param

    return {
        "name": request.param,
        "path": path,
        "source": path / "source_url.txt",
        "expected": path / "expected_output.json",
        "actual": path / "fixture" / "actual_output.json",
    }

def test_scenario_files_exist(scenario):
    assert scenario["source"].is_file()
    assert scenario["expected"].is_file()
    assert scenario["actual"].is_file()

def test_source_url_uses_rent_route(scenario):
    url = read_source_url(scenario["source"])
    assert urlsplit(url).path == "/homes/for_rent/"

def test_source_url_contains_expected_story_state(scenario):
    url = read_source_url(scenario["source"])
    state = extract_story_state(url)
    expected = load_json(scenario["expected"])

    assert state == expected

def test_actual_output_matches_expected(scenario):
    expected = load_json(scenario["expected"])
    actual = load_json(scenario["actual"])

    assert actual == expected

def test_output_route_is_correct(scenario):
    actual = load_json(scenario["actual"])
    assert actual["route"] == "/homes/for_rent/"

def test_output_contains_only_story_filter(scenario):
    actual = load_json(scenario["actual"])
    assert set(actual["filter_state"].keys()).issubset({"sto"})

def test_story_filter_is_true_when_present(scenario):
    actual = load_json(scenario["actual"])
    filter_state = actual["filter_state"]

    if "sto" in filter_state:
        assert filter_state["sto"] == {"value": True}

def test_unchecked_scenario_omits_story_filter(scenario):
    actual = load_json(scenario["actual"])

    if scenario["name"] == "single-story-unchecked":
        assert "sto" not in actual["filter_state"]

def test_checked_scenario_has_story_filter(scenario):
    actual = load_json(scenario["actual"])

    if scenario["name"] == "single-story-only":
        assert actual["filter_state"]["sto"] == {"value": True}
