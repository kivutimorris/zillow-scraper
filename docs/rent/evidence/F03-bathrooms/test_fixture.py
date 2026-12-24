"""Offline URL-state tests for Rent Bathrooms (F03)."""

import pytest

from conftest import (
    SCENARIO_NAMES,
    compare_bathroom_state,
    extract_bathroom_state,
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
def test_f03_bathroom_minimum_url_state(scenario_name):
    """Verify the saved Zillow URL has the expected bathrooms state."""
    scenario = load_scenario(scenario_name)
    source_url = load_source_url(scenario)

    search_query_state = parse_zillow_url(source_url)
    actual_bathroom_state = extract_bathroom_state(search_query_state)

    expected_bathroom_state = (
        scenario["input"]["expected_filter_state"]["baths"]
    )

    comparison = compare_bathroom_state(
        actual_bathroom_state,
        expected_bathroom_state,
    )

    expected_output = scenario["expected_output"]
    assert (
        expected_output["filter_state"]["baths"]
        == expected_bathroom_state
    )

    actual_baths = actual_bathroom_state["baths"]
    actual_baths_output = {
        "present": actual_bathroom_state["baths_present"],
    }

    if isinstance(actual_baths, dict):
        if "min" in actual_baths:
            actual_min = actual_baths["min"]
            actual_baths_output["min"] = actual_min
            actual_baths_output["min_type"] = type(actual_min).__name__

        for key, value in actual_baths.items():
            if key != "min":
                actual_baths_output[key] = value

    actual_output = {
        "scenario_id": scenario["scenario_id"],
        "status": "ACTUAL",
        "verification_type": "offline_url_parse",
        "source": "zillow_searchQueryState",
        "filter_state": {
            "baths": actual_baths_output,
        },
        "comparison": {
            **comparison["checks"],
            "passed": comparison["passed"],
        },
    }

    save_actual_output(
        scenario,
        actual_output,
        test_type="fixture",
    )

    assert comparison["passed"], (
        f"{scenario_name}: bathroom state did not match. "
        f"Actual={comparison['actual']}, "
        f"Expected={comparison['expected']}, "
        f"Checks={comparison['checks']}"
    )

    assert search_query_state.get("filterState", {}) == {
        key: value
        for key, value in search_query_state.get("filterState", {}).items()
    }

def test_f03_absent_baths_is_not_empty_baths():
    """An absent baths key must not be treated as an empty baths object."""
    absent_state = {
        "baths_present": False,
        "baths": None,
    }

    empty_state = {
        "baths_present": True,
        "baths": {},
    }

    expected_absent = {"present": False}

    absent_result = compare_bathroom_state(
        absent_state,
        expected_absent,
    )
    empty_result = compare_bathroom_state(
        empty_state,
        expected_absent,
    )

    assert absent_result["passed"] is True
    assert empty_result["passed"] is False


@pytest.mark.parametrize(
    ("actual_min", "expected_min", "expected_type_match"),
    [
        (1, 1, True),
        (1.5, 1.5, True),
        (1.0, 1, False),
        (1, 1.0, False),
    ],
)
def test_f03_minimum_preserves_numeric_type(
    actual_min,
    expected_min,
    expected_type_match,
):
    """Integer and decimal thresholds must preserve their JSON types."""
    actual_state = {
        "baths_present": True,
        "baths": {"min": actual_min},
    }

    expected_state = {
        "present": True,
        "min": expected_min,
    }

    result = compare_bathroom_state(actual_state, expected_state)

    assert result["checks"]["minimum_value_matches"] is True
    assert (
        result["checks"]["minimum_type_matches"]
        is expected_type_match
    )
    assert result["passed"] is expected_type_match
