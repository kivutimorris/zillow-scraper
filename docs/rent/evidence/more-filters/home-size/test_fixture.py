import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from filter.functions.url_state_adapter import extract_search_query_state

ROOT = Path(__file__).resolve().parent

SCENARIOS = (
    "min-only",
    "max-only",
    "min-and-max",
)

EXPECTED_ROUTE = "/homes/for_rent/"
ALLOWED_HOSTS = {"zillow.com", "www.zillow.com"}

def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))

@pytest.fixture(params=SCENARIOS)
def scenario_dir(request):
    return ROOT / request.param

def test_source_url_uses_https_and_zillow(scenario_dir):
    source_url = (
        (scenario_dir / "source_url.txt")
        .read_text(encoding="utf-8-sig")
        .strip()
    )
    parts = urlsplit(source_url)

    assert parts.scheme == "https"
    assert parts.hostname in ALLOWED_HOSTS

def test_source_url_uses_rent_route(scenario_dir):
    source_url = (
        (scenario_dir / "source_url.txt")
        .read_text(encoding="utf-8-sig")
        .strip()
    )

    assert urlsplit(source_url).path == EXPECTED_ROUTE

def test_source_url_contains_expected_sqft_state(scenario_dir):
    source_url = (
        (scenario_dir / "source_url.txt")
        .read_text(encoding="utf-8-sig")
        .strip()
    )
    source_state = extract_search_query_state(source_url)
    filter_state = source_state.get("filterState")

    assert isinstance(filter_state, dict)
    assert "sqft" in filter_state

    expected = read_json(scenario_dir / "expected_output.json")
    assert filter_state["sqft"] == expected["sqft"]

def test_expected_output_contains_only_sqft(scenario_dir):
    expected = read_json(scenario_dir / "expected_output.json")

    assert set(expected) == {"sqft"}
    assert isinstance(expected["sqft"], dict)

def test_expected_output_contains_valid_bounds(scenario_dir):
    expected = read_json(scenario_dir / "expected_output.json")
    sqft = expected["sqft"]

    assert sqft
    assert set(sqft).issubset({"min", "max"})

    for bound, value in sqft.items():
        assert isinstance(value, int)
        assert not isinstance(value, bool)
        assert value > 0

def test_actual_output_has_expected_structure(scenario_dir):
    actual = read_json(scenario_dir / "fixture" / "actual_output.json")

    assert set(actual) == {"route", "filter_state"}
    assert actual["route"] == EXPECTED_ROUTE
    assert set(actual["filter_state"]) == {"sqft"}

def test_actual_output_matches_expected(scenario_dir):
    expected = read_json(scenario_dir / "expected_output.json")
    actual = read_json(scenario_dir / "fixture" / "actual_output.json")

    assert actual["filter_state"] == expected

def test_actual_output_preserves_bound_types(scenario_dir):
    actual = read_json(scenario_dir / "fixture" / "actual_output.json")
    sqft = actual["filter_state"]["sqft"]

    for bound, value in sqft.items():
        assert bound in {"min", "max"}
        assert isinstance(value, int)
        assert not isinstance(value, bool)

def test_actual_output_contains_no_unrelated_filter_keys(scenario_dir):
    actual = read_json(scenario_dir / "fixture" / "actual_output.json")

    assert set(actual["filter_state"]) == {"sqft"}
