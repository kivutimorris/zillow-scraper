"""Expected-versus-actual tests for Rent Property Type scenarios."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest


REQUIRED_TOP_LEVEL_KEYS = {"route", "filter_state"}


def _require_actual(actual_output: dict[str, Any] | None) -> dict[str, Any]:
    """Skip dependent comparisons when the dedicated missing-output test fails."""
    if actual_output is None:
        pytest.skip(
            "actual_output.json is missing; see test_actual_output_exists "
            "for the actionable failure."
        )
    return actual_output


def _format_difference(expected: Any, actual: Any, path: str = "$") -> list[str]:
    """Return readable recursive JSON differences."""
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
                f"{path}: list length expected {len(expected)}, got {len(actual)}"
            )
        for index, (expected_item, actual_item) in enumerate(zip(expected, actual)):
            differences.extend(
                _format_difference(expected_item, actual_item, f"{path}[{index}]")
            )
        return differences

    # Avoid treating True and 1 as equivalent.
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
    differences = _format_difference(expected.get(section), actual.get(section), section)
    assert not differences, (
        f"Mismatch in {section} for scenario "
        f"'{scenario_dir.as_posix()}':\n  - "
        + "\n  - ".join(differences)
    )


def test_actual_output_exists(
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    """Require one offline URL-parser output per scenario."""
    actual_path = scenario_dir / "fixture" / "actual_output.json"

    assert actual_output is not None, (
        f"Missing offline URL-parser output: {actual_path}\n"
        "Run generate_actual_outputs.py to parse this scenario's "
        "source_url.txt and create fixture/actual_output.json."
    )

def test_output_has_required_structure(
    expected_output: dict[str, Any],
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    """Both files must expose route and filter_state objects."""
    actual = _require_actual(actual_output)

    for label, payload in (
        ("expected_output.json", expected_output),
        ("actual_output.json", actual),
    ):
        missing = REQUIRED_TOP_LEVEL_KEYS - set(payload)
        assert not missing, (
            f"{scenario_dir / label} is missing required key(s): "
            f"{', '.join(sorted(missing))}"
        )
        assert isinstance(payload["route"], str), (
            f"{scenario_dir / label}: 'route' must be a string"
        )
        assert isinstance(payload["filter_state"], dict), (
            f"{scenario_dir / label}: 'filter_state' must be an object"
        )


def test_route_matches_expected(
    expected_output: dict[str, Any],
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    """Compare the URL route independently of filter state."""
    actual = _require_actual(actual_output)
    _assert_section_matches("route", expected_output, actual, scenario_dir)


def test_filter_state_matches_expected(
    expected_output: dict[str, Any],
    actual_output: dict[str, Any] | None,
    scenario_dir: Path,
) -> None:
    """Compare every filter key/value, including explicit false values."""
    actual = _require_actual(actual_output)
    _assert_section_matches("filter_state", expected_output, actual, scenario_dir)
