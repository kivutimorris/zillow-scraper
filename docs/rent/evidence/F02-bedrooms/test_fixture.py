"""Offline fixture tests for F02 Rent Bedrooms.

These tests parse the supplied Zillow URLs without browser access.
They verify URL-state representation only, not live UI selection.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from conftest import (
    SCENARIO_NAMES,
    compare_bedroom_state,
    extract_bedroom_state,
    load_scenario,
    load_source_url,
    parse_zillow_url,
    save_actual_output,
)


@pytest.mark.parametrize(
    "scenario_name",
    SCENARIO_NAMES,
    ids=SCENARIO_NAMES,
)
def test_f02_fixture_bedroom_state(scenario_name: str) -> None:
    """Verify the supplied URL's beds state against its expected output."""
    scenario = load_scenario(scenario_name)
    scenario_dir: Path = scenario["scenario_dir"]

    source_url = load_source_url(
        scenario_dir,
        scenario["input"],
    )
    search_state = parse_zillow_url(source_url)

    expected_filter_state = scenario["input"]["expected_filter_state"]
    bedroom_result = compare_bedroom_state(
        search_state,
        expected_filter_state,
    )

    expected_output_beds = scenario["expected_output"]["filter_state"].get(
        "beds"
    )
    assert expected_output_beds == expected_filter_state.get("beds"), (
        f"{scenario_name}: input.json and expected_output.json disagree "
        "about the expected beds state."
    )

    actual_bedroom_state = extract_bedroom_state(search_state)
    actual_beds = actual_bedroom_state["beds"]
    actual_min = (
        actual_beds.get("min")
        if isinstance(actual_beds, dict)
        else None
    )

    actual_output = {
        "scenario_id": scenario["scenario_id"],
        "status": "ACTUAL",
        "verification_type": "offline_url_parse",
        "source": "zillow_searchQueryState",
        "filter_state": {
            "beds": {
                "present": actual_bedroom_state["beds_present"],
                **(
                    {
                        "min": actual_min,
                        "min_type": type(actual_min).__name__,
                    }
                    if (
                        isinstance(actual_beds, dict)
                        and "min" in actual_beds
                    )
                    else {}
                ),
                **(
                    {"value": actual_beds}
                    if (
                        actual_bedroom_state["beds_present"]
                        and not isinstance(actual_beds, dict)
                    )
                    else {}
                ),
            }
        },
        "comparison": {
            **bedroom_result["checks"],
            "passed": bedroom_result["passed"],
        },
    }

    save_actual_output(
        scenario_dir,
        actual_output,
        test_type="fixture",
    )

    assert bedroom_result["passed"], (
        f"{scenario_name}: bedroom state mismatch. "
        f"Actual: {bedroom_result['actual']}; "
        f"Expected: {bedroom_result['expected']}; "
        f"Checks: {bedroom_result['checks']}"
    )


def test_f02_absent_beds_is_not_empty_beds() -> None:
    """Ensure absent beds and present-but-empty beds remain distinct."""
    absent_state = {"filterState": {}}
    empty_state = {"filterState": {"beds": {}}}

    absent_result = extract_bedroom_state(absent_state)
    empty_result = extract_bedroom_state(empty_state)

    assert absent_result == {
        "beds_present": False,
        "beds": None,
    }
    assert empty_result == {
        "beds_present": True,
        "beds": {},
    }
    assert absent_result != empty_result
