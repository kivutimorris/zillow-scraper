"""Offline fixture tests for F01 Rent Price Range.

These tests parse supplied Zillow URLs without browser access.
Intentional mismatches are negative tests, not suite failures.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from conftest import (
    SCENARIO_NAMES,
    compare_outer_state,
    compare_price_state,
    extract_price_state,
    load_scenario,
    load_source_url,
    parse_zillow_url,
)


# These URLs intentionally contain values different from their
# expected_output.json specifications.
INTENTIONAL_MISMATCHES = {
    "min-only",
    "max-only",
}


@pytest.mark.parametrize(
    "scenario_name",
    SCENARIO_NAMES,
    ids=SCENARIO_NAMES,
)
def test_f01_fixture_price_state(scenario_name: str) -> None:
    """Verify expected matches and intentional negative cases."""

    scenario = load_scenario(scenario_name)
    scenario_dir: Path = scenario["scenario_dir"]

    source_url = load_source_url(
        scenario_dir,
        scenario["input"],
    )

    search_state = parse_zillow_url(source_url)

    price_result = compare_price_state(
        search_state,
        scenario["input"]["expected_filter_state"],
    )

    outer_result = compare_outer_state(
        search_state,
        scenario["input"]["expected_outer_state"],
    )

    if scenario_name in INTENTIONAL_MISMATCHES:
        assert not price_result["passed"], (
            f"{scenario_name}: expected the comparator to detect "
            "the intentional price mismatch, but it matched."
        )
        assert outer_result["passed"], (
            f"{scenario_name}: outer state should still match."
        )
    else:
        assert price_result["passed"], (
            f"{scenario_name}: price state mismatch. "
            f"Actual: {price_result['actual']}; "
            f"Expected: {price_result['expected']}; "
            f"Checks: {price_result['checks']}"
        )
        assert outer_result["passed"], (
            f"{scenario_name}: outer state mismatch. "
            f"Actual: {outer_result['actual']}; "
            f"Expected: {outer_result['expected']}; "
            f"Checks: {outer_result['checks']}"
        )


def test_f01_absent_mp_is_not_empty_mp() -> None:
    """Ensure absent mp and present-but-empty mp remain distinct."""

    absent_state = {
        "filterState": {},
        "listPriceActive": True,
    }

    empty_state = {
        "filterState": {"mp": {}},
        "listPriceActive": True,
    }

    absent_result = extract_price_state(absent_state)
    empty_result = extract_price_state(empty_state)

    assert absent_result == {
        "mp_present": False,
        "mp": None,
    }

    assert empty_result == {
        "mp_present": True,
        "mp": {},
    }

    assert absent_result != empty_result
