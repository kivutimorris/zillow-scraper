from pathlib import Path

from conftest import (
    EVIDENCE_ROOT,
    capture_actual_output,
    discover_scenarios,
    parse_zillow_search_state,
    save_actual_output,
)


EXPECTED_SCENARIOS = {
    "unchecked/studio-plus",
    "unchecked/1-plus",
    "unchecked/2-plus",
    "unchecked/3-plus",
    "unchecked/4-plus",
    "unchecked/5-plus",
    "checked/studio",
    "checked/1-bedroom",
    "checked/2-bedroom",
    "checked/3-bedroom",
    "checked/4-bedroom",
    "checked/5-bedroom",
}


def test_all_twelve_scenarios_are_present():
    """Ensure the evidence inventory contains exactly twelve scenarios."""
    actual = {
        directory.relative_to(EVIDENCE_ROOT).as_posix()
        for directory in discover_scenarios()
    }

    assert actual == EXPECTED_SCENARIOS


def test_input_schema(scenario_case):
    """Validate the required input fields and scenario identity."""
    data = scenario_case["input"]
    scenario = scenario_case["scenario"]

    assert data["scenario"] == scenario
    assert data["filter"] == "exact-match"

    assert data["mode"] in {"exact", "minimum"}

    assert "selected_bedrooms" in data
    assert isinstance(data["source_url"], str)
    assert data["source_url"]


def test_source_url_matches_input(scenario_case):
    """Ensure source_url.txt and input.json retain the same URL."""
    source_url = scenario_case["source_url"]
    input_url = scenario_case["input"]["source_url"]

    assert source_url
    assert source_url == input_url


def test_source_url_is_zillow_rent_search(scenario_case):
    """Validate the original URL host and rent-search route."""
    from urllib.parse import urlparse

    parsed = urlparse(scenario_case["source_url"])

    assert parsed.scheme == "https"
    assert parsed.hostname == "www.zillow.com"
    assert parsed.path == "/homes/for_rent/"


def test_expected_output_schema(scenario_case):
    """Validate the expected-output structure."""
    expected = scenario_case["expected"]

    assert expected["scenario"] == scenario_case["scenario"]
    assert expected["route"] == "/homes/for_rent/"

    assert isinstance(expected["filter_state"], dict)
    assert type(expected["beds_key_present"]) is bool

    assert isinstance(
        expected["expected_search_query_state"],
        dict,
    )

    assert isinstance(
        expected["expected_search_query_state"]["filterState"],
        dict,
    )


def test_expected_state_matches_original_url(scenario_case):
    """
    Ensure the complete expected search state agrees with
    the state encoded in the original Zillow URL.
    """
    source_state = parse_zillow_search_state(
        scenario_case["source_url"]
    )

    expected_state = scenario_case["expected"][
        "expected_search_query_state"
    ]

    assert expected_state == source_state


def test_beds_presence_marker_matches_expected_state(scenario_case):
    """Validate explicit presence or absence of filterState.beds."""
    expected = scenario_case["expected"]
    filter_state = expected["expected_search_query_state"][
        "filterState"
    ]

    beds_present = "beds" in filter_state

    assert beds_present is expected["beds_key_present"]


def test_beds_summary_matches_full_state(scenario_case):
    """Validate the compact beds summary against the full state."""
    expected = scenario_case["expected"]
    filter_state = expected["expected_search_query_state"][
        "filterState"
    ]

    if "beds" not in filter_state:
        assert expected["filter_state"]["beds"] is None
        assert expected["beds_key_present"] is False
        return

    full_beds = filter_state["beds"]
    summary_beds = expected["filter_state"]["beds"]

    assert isinstance(full_beds, dict)
    assert isinstance(summary_beds, dict)

    assert summary_beds == full_beds


def test_studio_plus_preserves_absent_beds_key(scenario_case):
    """Studio-plus must not be represented as an empty beds object."""
    if scenario_case["scenario"] != "unchecked/studio-plus":
        return

    expected = scenario_case["expected"]
    filter_state = expected["expected_search_query_state"][
        "filterState"
    ]

    assert "beds" not in filter_state
    assert expected["beds_key_present"] is False
    assert expected["filter_state"]["beds"] is None

    assert scenario_case["input"]["mode"] == "minimum"
    assert scenario_case["input"]["selected_bedrooms"] is None


def test_studio_exact_match_is_zero_to_zero(scenario_case):
    """Checked studio must explicitly represent zero bedrooms."""
    if scenario_case["scenario"] != "checked/studio":
        return

    expected = scenario_case["expected"]
    beds = expected["expected_search_query_state"][
        "filterState"
    ]["beds"]

    assert beds == {"min": 0, "max": 0}
    assert expected["filter_state"]["beds"] == {
        "min": 0,
        "max": 0,
    }

    assert scenario_case["input"]["mode"] == "exact"
    assert scenario_case["input"]["selected_bedrooms"] == 0


def test_minimum_only_scenarios_have_no_maximum(scenario_case):
    """Unchecked bedroom options must contain min only."""
    scenario = scenario_case["scenario"]

    if not scenario.startswith("unchecked/"):
        return

    if scenario == "unchecked/studio-plus":
        return

    expected = scenario_case["expected"]
    beds = expected["expected_search_query_state"][
        "filterState"
    ]["beds"]

    selected = scenario_case["input"]["selected_bedrooms"]

    assert scenario_case["input"]["mode"] == "minimum"
    assert set(beds.keys()) == {"min"}
    assert type(beds["min"]) is int
    assert beds["min"] == selected

    assert set(expected["filter_state"]["beds"].keys()) == {"min"}
    assert "max" not in beds
    assert "max" not in expected["filter_state"]["beds"]


def test_checked_scenarios_have_exact_minimum_and_maximum(scenario_case):
    """Checked bedroom options must have equal integer bounds."""
    if not scenario_case["scenario"].startswith("checked/"):
        return

    expected = scenario_case["expected"]
    beds = expected["expected_search_query_state"][
        "filterState"
    ]["beds"]

    selected = scenario_case["input"]["selected_bedrooms"]

    assert scenario_case["input"]["mode"] == "exact"
    assert set(beds.keys()) == {"min", "max"}

    assert type(beds["min"]) is int
    assert type(beds["max"]) is int

    assert beds["min"] == selected
    assert beds["max"] == selected


def test_bedroom_values_are_not_booleans(scenario_case):
    """Python booleans must not pass as integer bedroom values."""
    expected = scenario_case["expected"]
    filter_state = expected["expected_search_query_state"][
        "filterState"
    ]

    if "beds" not in filter_state:
        return

    beds = filter_state["beds"]

    for key, value in beds.items():
        assert key in {"min", "max"}
        assert type(value) is int

    summary = expected["filter_state"]["beds"]

    for key, value in summary.items():
        assert key in {"min", "max"}
        assert type(value) is int


def test_checked_and_unchecked_scenario_modes_are_consistent(
    scenario_case,
):
    """Ensure directory classification agrees with the selected mode."""
    scenario = scenario_case["scenario"]
    mode = scenario_case["input"]["mode"]

    if scenario.startswith("checked/"):
        assert mode == "exact"

    elif scenario.startswith("unchecked/"):
        assert mode == "minimum"


def test_adapter_actual_output_matches_expected(scenario_case):
    """
    Execute the repository URL-state adapter and compare its
    actual output with the complete expected F04 search state.
    """
    expected = scenario_case["expected"]

    # Execute the actual repository adapter.
    actual = capture_actual_output(scenario_case)

    # Persist actual output before assertions so discrepancies
    # remain available for investigation.
    output_path = save_actual_output(
        scenario_case,
        actual,
        overwrite=False,
    )

    expected_state = expected["expected_search_query_state"]
    actual_state = actual["search_query_state"]

    expected_filter_state = expected_state["filterState"]
    actual_filter_state = actual_state["filterState"]

    # Compare the complete decoded search state.
    assert actual_state == expected_state, (
        f"{scenario_case['scenario']}: complete search state mismatch. "
        f"Actual evidence: {output_path}"
    )

    # Compare route.
    assert actual["route"] == expected["route"]

    # Compare explicit beds-key presence.
    expected_beds_present = expected["beds_key_present"]

    assert actual["beds_key_present"] is expected_beds_present

    assert (
        ("beds" in actual_filter_state)
        is expected_beds_present
    )

    if not expected_beds_present:
        # Studio-plus must preserve genuine key absence.
        assert "beds" not in actual_filter_state
        assert actual["filter_state"]["beds"] is None
        assert expected_filter_state.get("beds") is None

        return

    # Validate the actual bedroom filter.
    actual_beds = actual_filter_state["beds"]
    expected_beds = expected_filter_state["beds"]

    assert isinstance(actual_beds, dict)

    # Exact key structure matters:
    # minimum-only = {"min"}
    # exact match  = {"min", "max"}
    assert set(actual_beds.keys()) == set(expected_beds.keys())

    for key, expected_value in expected_beds.items():
        actual_value = actual_beds[key]

        # bool must not be accepted as an integer.
        assert type(actual_value) is int, (
            f"{scenario_case['scenario']}: "
            f"beds.{key} must be an integer"
        )

        assert actual_value == expected_value

    # Compare the compact summary with the adapter output.
    assert actual["filter_state"]["beds"] == expected_beds
