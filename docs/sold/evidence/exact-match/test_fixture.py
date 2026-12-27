import json
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import pytest

ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"

EXPECTED_SCENARIOS = {
    "checked": {
        "studio": {"min": 0, "max": 0},
        "1-bedroom": {"min": 1, "max": 1},
        "2-bedroom": {"min": 2, "max": 2},
        "3-bedroom": {"min": 3, "max": 3},
        "4-bedroom": {"min": 4, "max": 4},
        "5-bedroom": {"min": 5, "max": 5},
    },
    "unchecked": {
        "any": None,
        "1-plus": {"min": 1},
        "2-plus": {"min": 2},
        "3-plus": {"min": 3},
        "4-plus": {"min": 4},
        "5-plus": {"min": 5},
    },
}

SCENARIOS = [
    (group, scenario)
    for group, scenarios in EXPECTED_SCENARIOS.items()
    for scenario in scenarios
]


def scenario_dir(group, scenario):
    return ROOT / group / scenario


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def expected_filter_state(group, scenario):
    beds = EXPECTED_SCENARIOS[group][scenario]
    return {} if beds is None else {"beds": beds}


def assert_same_types_and_values(expected, actual):
    assert type(actual) is type(expected), (
        f"Type mismatch: expected {type(expected).__name__}, "
        f"got {type(actual).__name__}"
    )

    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()

        for key in expected:
            assert_same_types_and_values(expected[key], actual[key])

    elif isinstance(expected, list):
        assert len(actual) == len(expected)

        for expected_item, actual_item in zip(expected, actual):
            assert_same_types_and_values(expected_item, actual_item)

    else:
        assert actual == expected


@pytest.mark.parametrize("group,scenario", SCENARIOS)
def test_scenario_files_exist(group, scenario):
    folder = scenario_dir(group, scenario)

    assert (folder / "source_url.txt").is_file()
    assert (folder / "expected_output.json").is_file()
    assert (folder / "fixture" / "actual_output.json").is_file()


@pytest.mark.parametrize("group,scenario", SCENARIOS)
def test_source_url_uses_sold_route(group, scenario):
    source = scenario_dir(group, scenario) / "source_url.txt"
    url = source.read_text(encoding="utf-8-sig").strip()

    parts = urlsplit(url)
    query_pairs = parse_qsl(parts.query, keep_blank_values=True)

    assert parts.scheme == "https"
    assert parts.hostname in {"www.zillow.com", "zillow.com"}
    assert parts.path == EXPECTED_ROUTE
    assert sum(
        key == "searchQueryState" for key, _ in query_pairs
    ) == 1


@pytest.mark.parametrize("group,scenario", SCENARIOS)
def test_expected_output_matches_manifest(group, scenario):
    expected = read_json(
        scenario_dir(group, scenario) / "expected_output.json"
    )

    assert expected["route"] == EXPECTED_ROUTE

    assert_same_types_and_values(
        expected_filter_state(group, scenario),
        expected["filter_state"],
    )


@pytest.mark.parametrize("group,scenario", SCENARIOS)
def test_actual_output_matches_expected(group, scenario):
    folder = scenario_dir(group, scenario)

    expected = read_json(folder / "expected_output.json")
    actual = read_json(folder / "fixture" / "actual_output.json")

    assert_same_types_and_values(expected, actual)


@pytest.mark.parametrize("group,scenario", SCENARIOS)
def test_bedroom_filter_matches_checkbox_behavior(group, scenario):
    actual = read_json(
        scenario_dir(group, scenario)
        / "fixture"
        / "actual_output.json"
    )

    filter_state = actual["filter_state"]
    expected_beds = EXPECTED_SCENARIOS[group][scenario]

    if expected_beds is None:
        assert "beds" not in filter_state
        assert filter_state == {}
        return

    assert set(filter_state) == {"beds"}
    assert set(filter_state["beds"]) == set(expected_beds)

    actual_beds = filter_state["beds"]

    for key, value in expected_beds.items():
        assert type(actual_beds[key]) is int
        assert actual_beds[key] == value

    if group == "checked":
        assert set(actual_beds) == {"min", "max"}
        assert actual_beds["min"] == actual_beds["max"]

    elif group == "unchecked":
        assert set(actual_beds) == {"min"}