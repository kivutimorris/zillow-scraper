import json
import math
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from generate_outputs import extract_commute_output


ROOT = Path(__file__).resolve().parent

ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}
EXPECTED_ROUTE = "/homes/for_rent/"

COMMUTE_FILTER_KEYS = {
    "comDest",
    "comMax",
    "comTime",
    "comMode",
}

COMMUTE_TOP_LEVEL_KEYS = {
    "commuteLat",
    "commuteLng",
}

SCENARIOS = sorted(
    path.parent
    for path in ROOT.rglob("expected_output.json")
)

SCENARIO_IDS = [
    path.relative_to(ROOT).as_posix()
    for path in SCENARIOS
]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(scenario_dir):
    return (
        scenario_dir / "source_url.txt"
    ).read_text(encoding="utf-8").strip()


def decode_source_url(source_url):
    parsed = urlsplit(source_url)

    assert parsed.scheme == "https"
    assert parsed.hostname in ALLOWED_HOSTS
    assert parsed.path == EXPECTED_ROUTE

    query = parse_qs(
        parsed.query,
        keep_blank_values=True,
    )

    values = query.get("searchQueryState", [])

    assert len(values) == 1

    state = json.loads(values[0])

    assert isinstance(state, dict)
    assert isinstance(state.get("filterState"), dict)

    return parsed, state


def project_commute_state(parsed, state):
    filter_state = state["filterState"]

    scoped_filter_state = {
        key: value
        for key, value in filter_state.items()
        if key in COMMUTE_FILTER_KEYS
    }

    top_level = {
        key: state[key]
        for key in COMMUTE_TOP_LEVEL_KEYS
        if key in state
    }

    return {
        "route": parsed.path,
        "filter_state": scoped_filter_state,
        "top_level": top_level,
    }


@pytest.mark.parametrize(
    "scenario_dir",
    SCENARIOS,
    ids=SCENARIO_IDS,
)
def test_source_url_matches_expected(scenario_dir):
    source_url = read_source_url(scenario_dir)
    parsed, source_state = decode_source_url(source_url)

    expected = read_json(
        scenario_dir / "expected_output.json"
    )

    source_projection = project_commute_state(
        parsed,
        source_state,
    )

    assert source_projection == expected


@pytest.mark.parametrize(
    "scenario_dir",
    SCENARIOS,
    ids=SCENARIO_IDS,
)
def test_adapter_output_matches_expected(scenario_dir):
    source_url = read_source_url(scenario_dir)

    expected = read_json(
        scenario_dir / "expected_output.json"
    )

    adapter_output = extract_commute_output(source_url)

    assert adapter_output == expected


@pytest.mark.parametrize(
    "scenario_dir",
    SCENARIOS,
    ids=SCENARIO_IDS,
)
def test_saved_actual_matches_expected(scenario_dir):
    expected = read_json(
        scenario_dir / "expected_output.json"
    )

    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert actual == expected


@pytest.mark.parametrize(
    "scenario_dir",
    SCENARIOS,
    ids=SCENARIO_IDS,
)
def test_output_schema_is_exact(scenario_dir):
    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert set(actual) == {
        "route",
        "filter_state",
        "top_level",
    }

    assert actual["route"] == EXPECTED_ROUTE

    assert set(actual["filter_state"]).issubset(
        COMMUTE_FILTER_KEYS
    )

    assert set(actual["top_level"]) == (
        COMMUTE_TOP_LEVEL_KEYS
    )


@pytest.mark.parametrize(
    "scenario_dir",
    SCENARIOS,
    ids=SCENARIO_IDS,
)
def test_destination_and_coordinates_are_preserved(
    scenario_dir,
):
    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    destination = actual["filter_state"]["comDest"]

    assert destination == {
        "value": "35 Mm Pictures, Lear Rd, Avon Lake, OH"
    }

    coordinates = actual["top_level"]

    for key in COMMUTE_TOP_LEVEL_KEYS:
        value = coordinates[key]

        assert isinstance(value, (int, float))
        assert not isinstance(value, bool)
        assert math.isfinite(value)

    assert coordinates["commuteLat"] == 41.505985
    assert coordinates["commuteLng"] == -81.98806


@pytest.mark.parametrize(
    "scenario_dir",
    SCENARIOS,
    ids=SCENARIO_IDS,
)
def test_shared_rent_flag_is_not_in_scoped_output(
    scenario_dir,
):
    expected = read_json(
        scenario_dir / "expected_output.json"
    )

    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert "fr" not in expected["filter_state"]
    assert "fr" not in actual["filter_state"]


def test_exactly_thirteen_scenarios_are_present():
    assert len(SCENARIOS) == 13
