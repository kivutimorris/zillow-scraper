"""Expected-versus-actual tests for Rent Other Amenities scenarios."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

REQUIRED_TOP_LEVEL_KEYS = {"route", "filter_state"}
RENT_ROUTE = "/homes/for_rent/"

OTHER_AMENITIES_KEYS = {
    "hbas",
    "basf",
    "basu",
    "dish",
    "eaa",
    "fit",
    "fur",
    "hrdwd",
    "hsia",
    "os",
    "pool",
    "uti",
    "wat",
}

SCENARIO_KEYS = {
    "basement": {"hbas", "basf", "basu"},
    "dishwasher": {"dish"},
    "elevator": {"eaa"},
    "fitness-center": {"fit"},
    "furnished": {"fur"},
    "hardwood-floors": {"hrdwd"},
    "high-speed-internet": {"hsia"},
    "outdoor-space": {"os"},
    "pool": {"pool"},
    "utilities-included": {"uti"},
    "waterfront": {"wat"},
}

def _require_actual(actual_output: dict[str, Any] | None) -> dict[str, Any]:
    if actual_output is None:
        pytest.skip(
            "actual_output.json is missing; see test_actual_output_exists "
            "for the actionable failure."
        )
    return actual_output

def _format_difference(
    expected: Any,
    actual: Any,
    path: str = "$",
) -> list[str]:
    differences: list[str] = []

    if isinstance(expected, dict) and isinstance(actual, dict):
        expected_keys = set(expected)
        actual_keys = set(actual)

        for key in sorted(expected_keys - actual_keys):
            differences.append(f"{path}.{key}: missing in actual output")

        for key in sorted(actual_keys - expected_keys):
            differences.append(f"{path}.{key}: unexpected in actual output")

        for key in sorted(expected_keys & actual_keys):
            differences.extend(
                _format_difference(expected[key], actual[key], f"{path}.{key}")
            )

        return differences

    if isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            differences.append(
                f"{path}: list length expected {len(expected)}, "
                f"got {len(actual)}"
            )

        for index, (expected_item, actual_item) in enumerate(
            zip(expected, actual)
        ):
            differences.extend(
                _format_difference(
                    expected_item, actual_item, f"{path}[{index}]"
                )
            )

        return differences

    if type(expected) is not type(actual) or expected != actual:
        differences.append(
            f"{path}: expected {expected!r} ({type(expected).__name__}), "
            f"got {actual!r} ({type(actual).__name__})"
        )

    return differences

def _assert_section_matches(
    section: str,
    expected: dict[str, Any],
    actual: dict[str, Any],
    scenario_dir: Path,
) -> None:
    differences = _format_difference(
        expected.get(section), actual.get(section), section
    )

    assert not differences, (
        f"Mismatch in {section} for scenario '{scenario_dir.name}':\n  - "
        + "\n  - ".join(differences)
    )

def test_scenario_source_url_exists(scenario_dir: Path) -> None:
    path = scenario_dir / "source_url.txt"
    assert path.is_file(), f"Missing scenario evidence file: {path}"

def test_actual_output_exists(
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    actual_path = scenario_dir / "fixture" / "actual_output.json"
    assert actual_output is not None, (
        f"Missing offline URL-parser output: {actual_path}\n"
        "Run generate_outputs.py to generate it."
    )

def test_output_has_required_structure(
    expected_output: dict[str, Any],
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    actual = _require_actual(actual_output)

    for label, payload in (
        ("expected_output.json", expected_output),
        ("actual_output.json", actual),
    ):
        missing = REQUIRED_TOP_LEVEL_KEYS - set(payload)
        assert not missing, (
            f"{scenario_dir / label} is missing required keys: "
            f"{', '.join(sorted(missing))}"
        )
        assert isinstance(payload["route"], str), (
            f"{scenario_dir / label}: route must be a string"
        )
        assert isinstance(payload["filter_state"], dict), (
            f"{scenario_dir / label}: filter_state must be an object"
        )

def test_route_matches_expected(
    expected_output: dict[str, Any],
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    actual = _require_actual(actual_output)
    _assert_section_matches("route", expected_output, actual, scenario_dir)

def test_filter_state_matches_expected(
    expected_output: dict[str, Any],
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    actual = _require_actual(actual_output)
    _assert_section_matches(
        "filter_state", expected_output, actual, scenario_dir
    )

def test_only_supported_other_amenities_keys_are_present(
    scenario_dir: Path,
    expected_output: dict[str, Any],
) -> None:
    filters = expected_output["filter_state"]
    unexpected = set(filters) - OTHER_AMENITIES_KEYS

    assert not unexpected, (
        f"{scenario_dir.name}: unexpected Other Amenities keys: "
        f"{', '.join(sorted(unexpected))}"
    )

def test_scenario_has_its_observed_keys(
    scenario_dir: Path,
    expected_output: dict[str, Any],
) -> None:
    expected_keys = SCENARIO_KEYS.get(scenario_dir.name)

    assert expected_keys is not None, (
        f"Unrecognized Other Amenities scenario: {scenario_dir.name}"
    )
    assert set(expected_output["filter_state"]) == expected_keys, (
        f"{scenario_dir.name}: expected captured keys "
        f"{sorted(expected_keys)!r}, "
        f"got {sorted(expected_output['filter_state'])!r}"
    )

def test_selected_filter_values_are_explicit_true(
    scenario_dir: Path,
    expected_output: dict[str, Any],
) -> None:
    filters = expected_output["filter_state"]

    for key, value in filters.items():
        assert value == {"value": True}, (
            f"{scenario_dir.name}: {key} must be exactly "
            '{"value": true}.'
        )

def test_observed_route_is_rent_route(
    scenario_dir: Path,
    expected_output: dict[str, Any],
) -> None:
    assert expected_output["route"] == RENT_ROUTE, (
        f"{scenario_dir.name}: expected observed route {RENT_ROUTE!r}, "
        f"got {expected_output['route']!r}"
    )
