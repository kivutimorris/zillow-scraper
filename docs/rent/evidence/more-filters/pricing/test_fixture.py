import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from filter.functions.url_state_adapter import extract_search_query_state

ROOT = Path(__file__).resolve().parent
ROUTE = "/homes/for_rent/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

SCENARIOS = {
    "deals-special-offers-checked": {
        "promo": {"value": True},
    },
    "deals-special-offers-unchecked": {},
    "short-term-lease-checked": {
        "stl": {"value": True},
    },
    "short-term-lease-unchecked": {},
    "both-checked": {
        "promo": {"value": True},
        "stl": {"value": True},
    },
    "both-unchecked": {},
}

def read_json(path):
    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)

def read_source_url(path):
    url = path.read_text(encoding="utf-8-sig").strip()
    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.hostname in ALLOWED_HOSTS
    assert parsed.path == ROUTE
    assert parsed.query

    return url

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_required_files_exist(scenario):
    scenario_dir = ROOT / scenario

    assert (scenario_dir / "source_url.txt").is_file()
    assert (scenario_dir / "expected_output.json").is_file()
    assert (scenario_dir / "fixture" / "actual_output.json").is_file()

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_has_expected_filter_state(scenario):
    url = read_source_url(ROOT / scenario / "source_url.txt")
    source_state = extract_search_query_state(url)

    assert isinstance(source_state, dict)
    assert isinstance(source_state.get("filterState", {}), dict)

    filter_state = source_state.get("filterState", {})
    scoped_state = {
        key: filter_state[key]
        for key in ("promo", "stl")
        if key in filter_state
    }

    assert scoped_state == SCENARIOS[scenario]

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_matches_scenario(scenario):
    expected = read_json(ROOT / scenario / "expected_output.json")

    assert expected == {
        "route": ROUTE,
        "filter_state": SCENARIOS[scenario],
    }

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_matches_expected(scenario):
    expected = read_json(ROOT / scenario / "expected_output.json")
    actual = read_json(ROOT / scenario / "fixture" / "actual_output.json")

    assert actual == expected

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_output_route_and_key_scope(scenario):
    actual = read_json(ROOT / scenario / "fixture" / "actual_output.json")

    assert actual["route"] == ROUTE
    assert set(actual["filter_state"]).issubset({"promo", "stl"})

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_checked_filters_use_boolean_true(scenario):
    actual = read_json(ROOT / scenario / "fixture" / "actual_output.json")

    for value in actual["filter_state"].values():
        assert value == {"value": True}
        assert type(value["value"]) is bool

@pytest.mark.parametrize(
    "scenario",
    [
        "deals-special-offers-unchecked",
        "short-term-lease-unchecked",
        "both-unchecked",
    ],
)
def test_unchecked_filters_are_omitted(scenario):
    actual = read_json(ROOT / scenario / "fixture" / "actual_output.json")

    assert actual["filter_state"] == {}

@pytest.mark.parametrize(
    ("scenario", "expected_keys"),
    [
        ("deals-special-offers-checked", {"promo"}),
        ("short-term-lease-checked", {"stl"}),
        ("both-checked", {"promo", "stl"}),
    ],
)
def test_checked_scenarios_have_exact_keys(scenario, expected_keys):
    actual = read_json(ROOT / scenario / "fixture" / "actual_output.json")

    assert set(actual["filter_state"]) == expected_keys
