import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"

DESTINATION = "35 Dollar Massage, E Ridge Rd, Rochester, NY"
LAT = 43.20234
LNG = -77.5671

SCENARIOS = {
    "destination/selected": {
        "comDest": {"value": DESTINATION},
        "comMax": {"value": 15},
    },
    "max-travel-time/any": {
        "comDest": {"value": DESTINATION},
    },
    "max-travel-time/15-min": {
        "comDest": {"value": DESTINATION},
        "comMax": {"value": 15},
    },
    "max-travel-time/30-min": {
        "comDest": {"value": DESTINATION},
        "comMax": {"value": 30},
    },
    "max-travel-time/45-min": {
        "comDest": {"value": DESTINATION},
        "comMax": {"value": 45},
    },
    "max-travel-time/60-min": {
        "comDest": {"value": DESTINATION},
        "comMax": {"value": 60},
    },
    "time-of-day/now": {
        "comDest": {"value": DESTINATION},
    },
    "time-of-day/off-peak": {
        "comDest": {"value": DESTINATION},
        "comTime": {"value": "offPeak"},
    },
    "time-of-day/rush-hour": {
        "comDest": {"value": DESTINATION},
        "comTime": {"value": "rushHour"},
    },
    "travel-mode/bike": {
        "comDest": {"value": DESTINATION},
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "biking"},
    },
    "travel-mode/drive": {
        "comDest": {"value": DESTINATION},
        "comTime": {"value": "rushHour"},
    },
    "travel-mode/transit": {
        "comDest": {"value": DESTINATION},
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "transit"},
    },
    "travel-mode/walk": {
        "comDest": {"value": DESTINATION},
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "walking"},
    },
}


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing file: {path.relative_to(ROOT)}"

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        pytest.fail(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}")

    assert isinstance(data, dict), (
        f"Expected a JSON object in {path.relative_to(ROOT)}"
    )

    return data


def expected_top_level() -> dict:
    return {
        "commuteLat": LAT,
        "commuteLng": LNG,
    }


@pytest.mark.parametrize(
    "scenario",
    SCENARIOS.keys(),
    ids=SCENARIOS.keys(),
)
def test_source_capture_exists(scenario):
    source_path = ROOT / scenario / "source_url.txt"

    assert source_path.is_file(), f"Missing source capture: {scenario}"

    source_url = source_path.read_text(encoding="utf-8").strip()

    assert source_url, f"Empty source capture: {scenario}"
    assert source_url.startswith("https://"), scenario
    assert "zillow.com" in source_url, scenario
    assert EXPECTED_ROUTE in source_url, (
        f"Unexpected route in source capture: {scenario}"
    )


@pytest.mark.parametrize(
    "scenario",
    SCENARIOS.keys(),
    ids=SCENARIOS.keys(),
)
def test_expected_output_exists(scenario):
    expected_path = ROOT / scenario / "expected_output.json"

    expected = read_json(expected_path)

    assert expected["route"] == EXPECTED_ROUTE
    assert expected["filter_state"] == {
        key: value
        for key, value in SCENARIOS[scenario].items()
    }
    assert expected["top_level"] == expected_top_level()


@pytest.mark.parametrize(
    "scenario",
    SCENARIOS.keys(),
    ids=SCENARIOS.keys(),
)
def test_actual_output_exists(scenario):
    actual_path = (
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    actual = read_json(actual_path)

    assert actual["route"] == EXPECTED_ROUTE
    assert isinstance(actual.get("filter_state"), dict)
    assert isinstance(actual.get("top_level"), dict)


@pytest.mark.parametrize(
    "scenario",
    SCENARIOS.keys(),
    ids=SCENARIOS.keys(),
)
def test_actual_matches_expected(scenario):
    expected_path = ROOT / scenario / "expected_output.json"
    actual_path = (
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    expected = read_json(expected_path)
    actual = read_json(actual_path)

    assert actual == expected, (
        f"Actual output differs from expected output: {scenario}\n"
        f"Expected: {json.dumps(expected, indent=2)}\n"
        f"Actual:   {json.dumps(actual, indent=2)}"
    )


def test_scenario_inventory_is_complete():
    discovered = {
        path.parent.relative_to(ROOT).as_posix()
        for path in ROOT.glob("**/expected_output.json")
    }

    assert discovered == set(SCENARIOS), (
        "Expected-output scenario inventory differs.\n"
        f"Missing: {sorted(set(SCENARIOS) - discovered)}\n"
        f"Unexpected: {sorted(discovered - set(SCENARIOS))}"
    )


def test_commute_destination_is_consistent():
    for scenario in SCENARIOS:
        expected = read_json(
            ROOT / scenario / "expected_output.json"
        )

        assert expected["filter_state"]["comDest"] == {
            "value": DESTINATION
        }, scenario

def test_drive_mode_uses_rush_hour_without_mode_key():
    expected = read_json(
        ROOT / "travel-mode/drive/expected_output.json"
    )

    assert "comMode" not in expected["filter_state"]
    assert expected["filter_state"]["comTime"] == {
        "value": "rushHour"
    }

def test_bike_transit_and_walk_include_rush_hour():
    for scenario in (
        "travel-mode/bike",
        "travel-mode/transit",
        "travel-mode/walk",
    ):
        expected = read_json(
            ROOT / scenario / "expected_output.json"
        )

        assert expected["filter_state"]["comTime"] == {
            "value": "rushHour"
        }, scenario


def test_destination_selected_matches_15_minute_state():
    destination = read_json(
        ROOT / "destination/selected/expected_output.json"
    )
    fifteen_minutes = read_json(
        ROOT / "max-travel-time/15-min/expected_output.json"
    )

    assert destination == fifteen_minutes


def test_any_and_now_omit_optional_values():
    for scenario in (
        "max-travel-time/any",
        "time-of-day/now",
    ):
        expected = read_json(
            ROOT / scenario / "expected_output.json"
        )

        assert "comMax" not in expected["filter_state"]
        assert "comTime" not in expected["filter_state"]


def test_commute_coordinates_are_top_level():
    for scenario in SCENARIOS:
        expected = read_json(
            ROOT / scenario / "expected_output.json"
        )

        assert expected["top_level"] == expected_top_level()

        assert "commuteLat" not in expected["filter_state"]
        assert "commuteLng" not in expected["filter_state"]