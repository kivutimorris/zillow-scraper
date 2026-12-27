import json

import pytest

from conftest import (
    BASEMENT_KEYS,
    EXPECTED_ROUTE,
    SCENARIOS,
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def expected_output_path(scenario_paths, scenario_name):
    return scenario_paths[scenario_name] / "expected_output.json"


def actual_output_path(scenario_paths, scenario_name):
    return (
        scenario_paths[scenario_name]
        / "fixture"
        / "actual_output.json"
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


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_source_url_exists(scenario_paths, scenario_name):
    source_file = (
        scenario_paths[scenario_name] / "source_url.txt"
    )

    assert source_file.is_file()
    assert source_file.read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_expected_output_exists(scenario_paths, scenario_name):
    path = expected_output_path(scenario_paths, scenario_name)

    assert path.is_file()
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_actual_output_exists(scenario_paths, scenario_name):
    path = actual_output_path(scenario_paths, scenario_name)

    assert path.is_file()
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
@pytest.mark.parametrize("output_type", ["expected", "actual"])
def test_output_is_valid_json(
    scenario_paths,
    scenario_name,
    output_type,
):
    path = (
        expected_output_path(scenario_paths, scenario_name)
        if output_type == "expected"
        else actual_output_path(scenario_paths, scenario_name)
    )

    data = read_json(path)

    assert isinstance(data, dict)


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_expected_output_matches_manifest(
    scenario_paths,
    scenario_name,
):
    data = read_json(
        expected_output_path(scenario_paths, scenario_name)
    )

    assert data == {
        "route": EXPECTED_ROUTE,
        "basement": SCENARIOS[scenario_name],
    }


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_actual_output_matches_manifest(
    scenario_paths,
    scenario_name,
):
    data = read_json(
        actual_output_path(scenario_paths, scenario_name)
    )

    assert data["basement"] == SCENARIOS[scenario_name]


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
def test_expected_output_matches_actual_output(
    scenario_paths,
    scenario_name,
):
    expected = read_json(
        expected_output_path(scenario_paths, scenario_name)
    )

    actual = read_json(
        actual_output_path(scenario_paths, scenario_name)
    )

    assert actual == expected, (
        f"{scenario_name}: expected and actual outputs differ.\n"
        f"Expected: {expected}\n"
        f"Actual: {actual}"
    )


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
@pytest.mark.parametrize("output_type", ["expected", "actual"])
def test_output_route(
    scenario_paths,
    scenario_name,
    output_type,
):
    path = (
        expected_output_path(scenario_paths, scenario_name)
        if output_type == "expected"
        else actual_output_path(scenario_paths, scenario_name)
    )

    data = read_json(path)

    assert data["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
@pytest.mark.parametrize("output_type", ["expected", "actual"])
def test_output_has_only_basement_keys(
    scenario_paths,
    scenario_name,
    output_type,
):
    path = (
        expected_output_path(scenario_paths, scenario_name)
        if output_type == "expected"
        else actual_output_path(scenario_paths, scenario_name)
    )

    data = read_json(path)

    assert set(data["basement"]).issubset(BASEMENT_KEYS)


@pytest.mark.parametrize("scenario_name", sorted(SCENARIOS))
@pytest.mark.parametrize("output_type", ["expected", "actual"])
def test_basement_values_are_boolean_true(
    scenario_paths,
    scenario_name,
    output_type,
):
    path = (
        expected_output_path(scenario_paths, scenario_name)
        if output_type == "expected"
        else actual_output_path(scenario_paths, scenario_name)
    )

    data = read_json(path)

    for key, value in data["basement"].items():
        assert value == {"value": True}, (
            f"{scenario_name}: unexpected state for {key}: {value}"
        )
        assert type(value["value"]) is bool
