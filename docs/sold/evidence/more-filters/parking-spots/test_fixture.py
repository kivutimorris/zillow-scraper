from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from generate_outputs import (
    EXPECTED_FILTER_STATES,
    EXPECTED_ROUTE,
    EXPECTED_SCENARIOS,
    EVIDENCE_ROOT,
    extract_actual_output,
    read_source_url,
)


SCENARIO_IDS = list(EXPECTED_SCENARIOS)


def scenario_paths(scenario: str) -> tuple[Path, Path, Path]:
    scenario_dir = EVIDENCE_ROOT / scenario

    return (
        scenario_dir / "source_url.txt",
        scenario_dir / "expected_output.json",
        scenario_dir / "fixture" / "actual_output.json",
    )


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing JSON file: {path}"

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    assert isinstance(data, dict), f"Expected JSON object: {path}"
    return data


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_source_url_exists_and_is_valid(scenario: str) -> None:
    source_path, _, _ = scenario_paths(scenario)

    url = read_source_url(source_path)
    parsed = urlsplit(url)
    query_values = parse_qs(parsed.query, keep_blank_values=True)

    assert parsed.scheme == "https"
    assert parsed.hostname in {"zillow.com", "www.zillow.com"}
    assert parsed.path == EXPECTED_ROUTE
    assert len(query_values.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_expected_output_exists(scenario: str) -> None:
    _, expected_path, _ = scenario_paths(scenario)

    assert expected_path.is_file(), (
        f"Missing expected output for {scenario}"
    )


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_actual_output_exists(scenario: str) -> None:
    _, _, actual_path = scenario_paths(scenario)

    assert actual_path.is_file(), (
        f"Missing actual output for {scenario}"
    )


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_expected_output_matches_manifest(scenario: str) -> None:
    _, expected_path, _ = scenario_paths(scenario)

    expected = read_json(expected_path)

    assert expected == EXPECTED_SCENARIOS[scenario]


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_actual_output_matches_adapter(scenario: str) -> None:
    source_path, _, actual_path = scenario_paths(scenario)

    url = read_source_url(source_path)
    actual = read_json(actual_path)

    assert actual == extract_actual_output(url)


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_actual_output_matches_expected(scenario: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario)

    expected = read_json(expected_path)
    actual = read_json(actual_path)

    assert actual == expected


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_route_is_sold(scenario: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario)

    expected = read_json(expected_path)
    actual = read_json(actual_path)

    assert expected["route"] == EXPECTED_ROUTE
    assert actual["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_only_parking_spots_key_is_included(scenario: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario)

    for path in (expected_path, actual_path):
        output = read_json(path)
        filter_state = output["filter_state"]

        assert isinstance(filter_state, dict)
        assert set(filter_state).issubset({"parks"})


@pytest.mark.parametrize("scenario", SCENARIO_IDS)
def test_parking_spots_minimum_matches_scenario(
    scenario: str,
) -> None:
    _, expected_path, actual_path = scenario_paths(scenario)

    expected_minimum = (
        None if scenario == "any"
        else int(scenario.split("-", 1)[0])
    )

    for path in (expected_path, actual_path):
        filter_state = read_json(path)["filter_state"]

        if expected_minimum is None:
            assert "parks" not in filter_state
            continue

        assert "parks" in filter_state

        parks = filter_state["parks"]

        assert isinstance(parks, dict)
        assert set(parks) == {"min"}

        minimum = parks["min"]

        # bool is a subclass of int in Python.
        # Require the exact integer type.
        assert type(minimum) is int
        assert minimum == expected_minimum


def test_any_scenario_has_no_parking_filter() -> None:
    assert EXPECTED_FILTER_STATES["any"] == {}

    _, expected_path, actual_path = scenario_paths("any")

    assert read_json(expected_path)["filter_state"] == {}
    assert read_json(actual_path)["filter_state"] == {}


def test_all_five_scenarios_are_registered() -> None:
    assert set(EXPECTED_SCENARIOS) == {
        "any",
        "1-plus",
        "2-plus",
        "3-plus",
        "4-plus",
    }

    assert len(EXPECTED_SCENARIOS) == 5


def test_garage_filter_is_outside_this_evidence_scope() -> None:
    for scenario in SCENARIO_IDS:
        _, expected_path, actual_path = scenario_paths(scenario)

        for path in (expected_path, actual_path):
            filter_state = read_json(path)["filter_state"]

            assert "gar" not in filter_state
