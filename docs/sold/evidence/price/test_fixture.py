import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from filter.functions.url_state_adapter import extract_search_query_state

ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"

SCENARIOS = [
    ("max-only", {"max": 10000}),
    ("min-max", {"min": 20000, "max": 30000}),
    ("min-only", {"min": 10000}),
]


@pytest.fixture(params=SCENARIOS, ids=[item[0] for item in SCENARIOS])
def scenario_data(request):
    scenario, expected_price = request.param
    scenario_dir = ROOT / scenario

    source_url = (scenario_dir / "source_url.txt").read_text(
        encoding="utf-8-sig"
    ).strip()

    expected = json.loads(
        (scenario_dir / "expected_output.json").read_text(encoding="utf-8-sig")
    )

    actual_path = scenario_dir / "fixture" / "actual_output.json"
    actual = json.loads(actual_path.read_text(encoding="utf-8-sig"))

    state = extract_search_query_state(source_url)

    return {
        "scenario": scenario,
        "expected_price": expected_price,
        "source_url": source_url,
        "source_state": state,
        "expected": expected,
        "actual": actual,
        "actual_path": actual_path,
    }


def test_source_url_is_https_zillow(scenario_data):
    parts = urlsplit(scenario_data["source_url"])
    assert parts.scheme == "https"
    assert parts.hostname in {"www.zillow.com", "zillow.com"}


def test_source_url_uses_sold_route(scenario_data):
    assert urlsplit(scenario_data["source_url"]).path == EXPECTED_ROUTE


def test_source_url_has_search_query_state(scenario_data):
    query = parse_qs(urlsplit(scenario_data["source_url"]).query)
    assert len(query.get("searchQueryState", [])) == 1


def test_adapter_returns_filter_state(scenario_data):
    state = scenario_data["source_state"]
    assert isinstance(state, dict)
    assert isinstance(state.get("filterState"), dict)


def test_source_price_matches_scenario(scenario_data):
    filter_state = scenario_data["source_state"]["filterState"]
    assert filter_state.get("price") == scenario_data["expected_price"]


def test_expected_output_has_correct_schema(scenario_data):
    expected = scenario_data["expected"]
    assert expected == {
        "route": EXPECTED_ROUTE,
        "filter_state": {"price": scenario_data["expected_price"]},
    }


def test_actual_output_exists(scenario_data):
    assert scenario_data["actual_path"].is_file()
    assert scenario_data["actual_path"].stat().st_size > 0


def test_actual_output_matches_expected(scenario_data):
    assert scenario_data["actual"] == scenario_data["expected"]


def test_actual_output_contains_only_scoped_price_filter(scenario_data):
    actual = scenario_data["actual"]
    assert actual["route"] == EXPECTED_ROUTE
    assert set(actual["filter_state"]) == {"price"}
    assert actual["filter_state"]["price"] == scenario_data["expected_price"]

    for value in actual["filter_state"]["price"].values():
        assert isinstance(value, int)
        assert not isinstance(value, bool)
        assert value > 0
