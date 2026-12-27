import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from conftest import EXPECTED_ROUTE


def read_json(path: Path):
    assert path.is_file(), f"Missing JSON file: {path}"

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def read_source_url(path: Path):
    assert path.is_file(), f"Missing source URL: {path}"

    url = path.read_text(encoding="utf-8").strip()

    assert url, f"Source URL is empty: {path}"

    return url


def expected_output_for(scenario_name, manifest):
    return {
        "filter_state": {
            "built": manifest[scenario_name]["built"],
        },
        "route": EXPECTED_ROUTE,
    }


def extract_scoped_adapter_output(url, adapter):
    parsed_url = urlsplit(url)

    adapter_state = adapter(url)

    assert isinstance(adapter_state, dict), (
        "Adapter must return a dictionary."
    )

    filter_state = adapter_state.get("filterState")

    assert isinstance(filter_state, dict), (
        "Adapter output must contain a filterState dictionary."
    )

    scoped_state = {}

    if "built" in filter_state:
        scoped_state["built"] = filter_state["built"]

    return {
        "filter_state": scoped_state,
        "route": parsed_url.path,
    }


def assert_valid_built_state(output, scenario_name):
    filter_state = output.get("filter_state")

    assert isinstance(filter_state, dict), (
        f"{scenario_name}: filter_state must be a dictionary."
    )

    assert "built" in filter_state, (
        f"{scenario_name}: built must be present."
    )

    built = filter_state["built"]

    assert isinstance(built, dict), (
        f"{scenario_name}: built must be a dictionary."
    )

    assert built, (
        f"{scenario_name}: built must contain at least one bound."
    )

    assert set(built).issubset({"min", "max"}), (
        f"{scenario_name}: built contains unsupported keys: "
        f"{set(built) - {'min', 'max'}}"
    )

    for bound_name, value in built.items():
        assert type(value) is int, (
            f"{scenario_name}: built.{bound_name} must be an integer, "
            f"not {type(value).__name__}."
        )

    if "min" in built and "max" in built:
        assert built["min"] <= built["max"], (
            f"{scenario_name}: minimum year cannot exceed maximum year."
        )


def test_exactly_three_registered_scenarios(scenario_names):
    assert scenario_names == {
        "max-only",
        "min-only",
        "min-and-max",
    }

    assert len(scenario_names) == 3

def test_exactly_three_scenario_directories(
    scenario_directories,
    scenario_names,
):
    # Ignore Python-generated cache directories.
    actual_scenario_directories = {
        name
        for name in scenario_directories
        if name in scenario_names
    }

    assert actual_scenario_directories == scenario_names, (
        "Scenario directories do not match the registered manifest. "
        f"Expected: {sorted(scenario_names)}; "
        f"Found: {sorted(actual_scenario_directories)}"
    )



@pytest.mark.parametrize(
    "scenario_name",
    [
        "max-only",
        "min-only",
        "min-and-max",
    ],
)
def test_source_url_has_correct_zillow_host_and_route(
    scenario_name,
    evidence_root,
):
    scenario_dir = evidence_root / scenario_name
    url = read_source_url(scenario_dir / "source_url.txt")

    parsed_url = urlsplit(url)

    assert parsed_url.scheme == "https", (
        f"{scenario_name}: source URL must use HTTPS."
    )

    assert parsed_url.hostname == "www.zillow.com", (
        f"{scenario_name}: unexpected Zillow host: "
        f"{parsed_url.hostname}"
    )

    assert parsed_url.path == EXPECTED_ROUTE, (
        f"{scenario_name}: unexpected route: {parsed_url.path}"
    )

    assert parsed_url.query, (
        f"{scenario_name}: source URL has no query string."
    )


@pytest.mark.parametrize(
    "scenario_name",
    [
        "max-only",
        "min-only",
        "min-and-max",
    ],
)
def test_expected_output_matches_independent_manifest(
    scenario_name,
    evidence_root,
    scenario_manifest,
):
    scenario_dir = evidence_root / scenario_name

    actual_file_content = read_json(
        scenario_dir / "expected_output.json"
    )

    independent_expected = expected_output_for(
        scenario_name,
        scenario_manifest,
    )

    assert actual_file_content == independent_expected, (
        f"{scenario_name}: expected_output.json does not match "
        "the independent manifest."
    )


@pytest.mark.parametrize(
    "scenario_name",
    [
        "max-only",
        "min-only",
        "min-and-max",
    ],
)
def test_actual_output_matches_expected_output(
    scenario_name,
    evidence_root,
):
    scenario_dir = evidence_root / scenario_name

    expected = read_json(
        scenario_dir / "expected_output.json"
    )

    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert actual == expected, (
        f"{scenario_name}: actual_output.json differs from "
        "expected_output.json."
    )


@pytest.mark.parametrize(
    "scenario_name",
    [
        "max-only",
        "min-only",
        "min-and-max",
    ],
)
def test_adapter_extraction_matches_actual_output(
    scenario_name,
    evidence_root,
    adapter,
):
    scenario_dir = evidence_root / scenario_name

    url = read_source_url(
        scenario_dir / "source_url.txt"
    )

    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    adapter_output = extract_scoped_adapter_output(
        url,
        adapter,
    )

    assert adapter_output == actual, (
        f"{scenario_name}: adapter extraction differs from "
        "fixture/actual_output.json."
    )


@pytest.mark.parametrize(
    "scenario_name",
    [
        "max-only",
        "min-only",
        "min-and-max",
    ],
)
def test_built_contains_only_integer_min_and_max(
    scenario_name,
    evidence_root,
):
    scenario_dir = evidence_root / scenario_name

    expected = read_json(
        scenario_dir / "expected_output.json"
    )

    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert_valid_built_state(expected, scenario_name)
    assert_valid_built_state(actual, scenario_name)


@pytest.mark.parametrize(
    ("scenario_name", "expected_bounds"),
    [
        ("max-only", {"max": 2025}),
        ("min-only", {"min": 2000}),
        ("min-and-max", {"max": 2025, "min": 2020}),
    ],
)
def test_missing_bounds_remain_omitted(
    scenario_name,
    expected_bounds,
    evidence_root,
):
    scenario_dir = evidence_root / scenario_name

    expected = read_json(
        scenario_dir / "expected_output.json"
    )

    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    # Verify the exact set of bounds, not merely their values.
    assert expected["filter_state"]["built"] == expected_bounds
    assert actual["filter_state"]["built"] == expected_bounds

    # Missing bounds must not be represented as null, empty strings,
    # zero, or other placeholder values.
    assert set(actual["filter_state"]["built"]) == set(expected_bounds)

    for bound_name in ("min", "max"):
        if bound_name not in expected_bounds:
            assert bound_name not in actual["filter_state"]["built"]
