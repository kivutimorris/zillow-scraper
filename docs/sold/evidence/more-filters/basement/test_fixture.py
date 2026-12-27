import json

import pytest

from conftest import (
    BASEMENT_KEYS,
    EXPECTED_ROUTE,
    SCENARIOS,
)


def test_exactly_four_scenario_directories(
    scenario_directories,
    scenario_names,
):
    assert scenario_directories == scenario_names, (
        "Scenario directories do not match the registered manifest. "
        f"Expected: {sorted(scenario_names)}; "
        f"Found: {sorted(scenario_directories)}"
    )


@pytest.mark.parametrize(
    "scenario_name",
    sorted(SCENARIOS),
)
def test_source_url_exists(
    scenario_paths,
    scenario_name,
):
    source_file = (
        scenario_paths[scenario_name] / "source_url.txt"
    )

    assert source_file.is_file()
    assert source_file.read_text(encoding="utf-8").strip()


@pytest.mark.parametrize(
    "scenario_name",
    sorted(SCENARIOS),
)
def test_actual_output_exists(
    scenario_paths,
    scenario_name,
):
    output_file = (
        scenario_paths[scenario_name]
        / "fixture"
        / "actual_output.json"
    )

    assert output_file.is_file()
    assert output_file.stat().st_size > 0


@pytest.mark.parametrize(
    "scenario_name",
    sorted(SCENARIOS),
)
def test_actual_output_is_valid_json(
    scenario_paths,
    scenario_name,
):
    output_file = (
        scenario_paths[scenario_name]
        / "fixture"
        / "actual_output.json"
    )

    data = json.loads(
        output_file.read_text(encoding="utf-8")
    )

    assert isinstance(data, dict)


@pytest.mark.parametrize(
    "scenario_name",
    sorted(SCENARIOS),
)
def test_actual_output_route(
    scenario_paths,
    scenario_name,
):
    output_file = (
        scenario_paths[scenario_name]
        / "fixture"
        / "actual_output.json"
    )

    data = json.loads(
        output_file.read_text(encoding="utf-8")
    )

    assert data["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize(
    "scenario_name",
    sorted(SCENARIOS),
)
def test_actual_output_has_only_basement_keys(
    scenario_paths,
    scenario_name,
):
    output_file = (
        scenario_paths[scenario_name]
        / "fixture"
        / "actual_output.json"
    )

    data = json.loads(
        output_file.read_text(encoding="utf-8")
    )

    assert set(data["basement"]).issubset(BASEMENT_KEYS)


@pytest.mark.parametrize(
    "scenario_name",
    sorted(SCENARIOS),
)
def test_actual_output_matches_manifest(
    scenario_paths,
    scenario_name,
):
    output_file = (
        scenario_paths[scenario_name]
        / "fixture"
        / "actual_output.json"
    )

    data = json.loads(
        output_file.read_text(encoding="utf-8")
    )

    assert data["basement"] == SCENARIOS[scenario_name]


@pytest.mark.parametrize(
    "scenario_name",
    sorted(SCENARIOS),
)
def test_basement_values_are_boolean_true(
    scenario_paths,
    scenario_name,
):
    output_file = (
        scenario_paths[scenario_name]
        / "fixture"
        / "actual_output.json"
    )

    data = json.loads(
        output_file.read_text(encoding="utf-8")
    )

    for key, value in data["basement"].items():
        assert value == {"value": True}, (
            f"{scenario_name}: unexpected state for {key}: {value}"
        )
        assert type(value["value"]) is bool
