import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from conftest import (
    EVIDENCE_ROOT,
    EXPECTED_ROUTE,
    SCENARIOS,
    VIEW_KEYS,
)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def get_scenario_paths(scenario_name: str) -> dict:
    scenario_dir = EVIDENCE_ROOT / scenario_name

    return {
        "directory": scenario_dir,
        "source": scenario_dir / "source_url.txt",
        "expected": scenario_dir / "expected_output.json",
        "actual": scenario_dir / "fixture" / "actual_output.json",
    }


def test_exact_scenario_directories(scenario_directories, scenario_names):
    assert scenario_directories == scenario_names


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_scenario_files_exist(scenario_name):
    paths = get_scenario_paths(scenario_name)

    assert paths["source"].is_file()
    assert paths["expected"].is_file()
    assert paths["actual"].is_file()


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_source_url_is_valid(scenario_name):
    paths = get_scenario_paths(scenario_name)
    url = read_source_url(paths["source"])
    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.hostname in {"www.zillow.com", "zillow.com"}
    assert parsed.path == EXPECTED_ROUTE

    query_values = parse_qs(
        parsed.query,
        keep_blank_values=True,
    ).get("searchQueryState", [])

    assert len(query_values) == 1


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_expected_output_matches_manifest(scenario_name):
    paths = get_scenario_paths(scenario_name)
    expected = read_json(paths["expected"])

    assert expected == SCENARIOS[scenario_name]


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_actual_output_matches_manifest(scenario_name):
    paths = get_scenario_paths(scenario_name)
    actual = read_json(paths["actual"])

    assert actual == SCENARIOS[scenario_name]


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_expected_and_actual_outputs_match(scenario_name):
    paths = get_scenario_paths(scenario_name)

    expected = read_json(paths["expected"])
    actual = read_json(paths["actual"])

    assert actual == expected


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_only_view_keys_are_present(scenario_name):
    paths = get_scenario_paths(scenario_name)
    actual = read_json(paths["actual"])

    assert set(actual).issubset(VIEW_KEYS)


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_selected_view_values_are_boolean_true(scenario_name):
    paths = get_scenario_paths(scenario_name)
    actual = read_json(paths["actual"])

    for key, state in actual.items():
        assert isinstance(state, dict), key
        assert set(state) == {"value"}, key
        assert type(state["value"]) is bool, key
        assert state["value"] is True, key


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_view_key_set_matches_scenario(scenario_name):
    paths = get_scenario_paths(scenario_name)
    actual = read_json(paths["actual"])

    expected_keys = set(SCENARIOS[scenario_name])
    actual_keys = set(actual)

    assert actual_keys == expected_keys


def test_manifest_contains_exactly_fifteen_scenarios():
    assert set(SCENARIOS) == {
        "city",
        "mountain",
        "park",
        "water",
        "combination/city-and-mountain",
        "combination/city-and-park",
        "combination/city-and-water",
        "combination/mountain-and-park",
        "combination/mountain-and-water",
        "combination/park-and-water",
        "combination/city-and-mountain-and-park",
        "combination/city-and-mountain-and-water",
        "combination/city-and-park-and-water",
        "combination/mountain-and-park-and-water",
        "combination/all-four",
    }
