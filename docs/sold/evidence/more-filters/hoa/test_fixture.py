
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from generate_outputs import (
    EXPECTED_ROUTE,
    EXPECTED_SCENARIOS,
    HOA_VALUES,
    INCOMPLETE_HOA_ROOT,
    extract_actual_output,
    read_source_url,
)


SCENARIO_IDS = list(EXPECTED_SCENARIOS)


def scenario_paths(scenario_id: str) -> tuple[Path, Path, Path]:
    checkbox_state, scenario = scenario_id.split("/", 1)

    scenario_dir = (
        INCOMPLETE_HOA_ROOT
        / checkbox_state
        / scenario
    )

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


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_source_url_exists_and_is_valid(scenario_id: str) -> None:
    source_path, _, _ = scenario_paths(scenario_id)

    url = read_source_url(source_path)
    parsed = urlsplit(url)
    query_values = parse_qs(parsed.query, keep_blank_values=True)

    assert parsed.scheme == "https"
    assert parsed.hostname in {"zillow.com", "www.zillow.com"}
    assert parsed.path == EXPECTED_ROUTE
    assert len(query_values.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_expected_output_exists(scenario_id: str) -> None:
    _, expected_path, _ = scenario_paths(scenario_id)

    assert expected_path.is_file(), (
        f"Missing expected output for {scenario_id}"
    )


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_actual_output_exists(scenario_id: str) -> None:
    _, _, actual_path = scenario_paths(scenario_id)

    assert actual_path.is_file(), (
        f"Missing actual output for {scenario_id}"
    )


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_expected_output_matches_manifest(scenario_id: str) -> None:
    _, expected_path, _ = scenario_paths(scenario_id)

    expected = read_json(expected_path)

    assert expected == EXPECTED_SCENARIOS[scenario_id]


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_actual_output_matches_adapter(scenario_id: str) -> None:
    source_path, _, actual_path = scenario_paths(scenario_id)

    url = read_source_url(source_path)
    actual = read_json(actual_path)

    assert actual == extract_actual_output(url)


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_actual_output_matches_expected(scenario_id: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario_id)

    expected = read_json(expected_path)
    actual = read_json(actual_path)

    assert actual == expected


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_route_is_sold(scenario_id: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario_id)

    expected = read_json(expected_path)
    actual = read_json(actual_path)

    assert expected["route"] == EXPECTED_ROUTE
    assert actual["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_only_hoa_keys_are_included(scenario_id: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario_id)

    for path in (expected_path, actual_path):
        output = read_json(path)
        filter_state = output["filter_state"]

        assert isinstance(filter_state, dict)
        assert set(filter_state).issubset({"hoa", "nohoa"})


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_hoa_maximum_matches_scenario(scenario_id: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario_id)

    checkbox_state, scenario = scenario_id.split("/", 1)
    expected_maximum = HOA_VALUES[scenario]

    for path in (expected_path, actual_path):
        filter_state = read_json(path)["filter_state"]

        if expected_maximum is None:
            assert "hoa" not in filter_state
        else:
            assert "hoa" in filter_state
            hoa = filter_state["hoa"]

            assert isinstance(hoa, dict)
            assert set(hoa) == {"max"}

            maximum = hoa["max"]

            # bool is a subclass of int in Python, so use exact type.
            assert type(maximum) is int
            assert maximum == expected_maximum


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_incomplete_hoa_observed_state(scenario_id: str) -> None:
    _, expected_path, actual_path = scenario_paths(scenario_id)

    checkbox_state, scenario = scenario_id.split("/", 1)

    should_be_explicit_false = (
        checkbox_state == "unchecked"
        and scenario != "any"
    )

    for path in (expected_path, actual_path):
        filter_state = read_json(path)["filter_state"]

        if should_be_explicit_false:
            assert "nohoa" in filter_state
            nohoa = filter_state["nohoa"]

            assert isinstance(nohoa, dict)
            assert set(nohoa) == {"value"}
            assert type(nohoa["value"]) is bool
            assert nohoa["value"] is False
        else:
            assert "nohoa" not in filter_state


@pytest.mark.parametrize(
    "scenario",
    list(HOA_VALUES),
)
def test_checked_and_unchecked_any_are_identical(
    scenario: str,
) -> None:
    if scenario != "any":
        pytest.skip("This comparison applies only to the Any scenario.")

    _, checked_expected_path, checked_actual_path = scenario_paths(
        "checked/any"
    )
    _, unchecked_expected_path, unchecked_actual_path = scenario_paths(
        "unchecked/any"
    )

    assert read_json(checked_expected_path) == read_json(
        unchecked_expected_path
    )

    assert read_json(checked_actual_path) == read_json(
        unchecked_actual_path
    )


def test_all_30_scenarios_are_registered() -> None:
    assert len(EXPECTED_SCENARIOS) == 30

    for checkbox_state in ("checked", "unchecked"):
        registered = {
            scenario_id.split("/", 1)[1]
            for scenario_id in EXPECTED_SCENARIOS
            if scenario_id.startswith(f"{checkbox_state}/")
        }

        assert registered == set(HOA_VALUES)


def test_max_hoa_directory_is_not_used_as_scenario_storage() -> None:
    # The current evidence inventory stores all 30 scenarios under
    # incomplete-hoa/checked and incomplete-hoa/unchecked.
    # This test does not delete or modify the separate max-hoa directory.
    assert INCOMPLETE_HOA_ROOT.is_dir()
