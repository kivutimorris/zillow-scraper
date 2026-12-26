import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from filter.functions.url_state_adapter import extract_search_query_state


ROOT = Path(__file__).resolve().parent
ROUTE = "/homes/for_rent/"

SCENARIOS = {
    "any": None,
    "1-day": "1",
    "7-days": "7",
    "14-days": "14",
    "30-days": "30",
    "90-days": "90",
    "6-months": "6m",
    "12-months": "12m",
    "24-months": "24m",
    "36-months": "36m",
}


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing file: {path}"
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_source_url(scenario: str) -> str:
    path = ROOT / scenario / "source_url.txt"
    assert path.is_file(), f"Missing source URL: {path}"
    return path.read_text(encoding="utf-8-sig").strip()


@pytest.mark.parametrize("scenario,expected_value", SCENARIOS.items())
def test_source_url_is_valid(scenario, expected_value):
    url = read_source_url(scenario)
    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.hostname in {"www.zillow.com", "zillow.com"}
    assert parsed.path == ROUTE

    query = parse_qs(parsed.query, keep_blank_values=True)
    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("scenario,expected_value", SCENARIOS.items())
def test_source_adapter_contains_expected_doz(scenario, expected_value):
    state = extract_search_query_state(read_source_url(scenario))

    assert isinstance(state, dict)
    assert isinstance(state.get("filterState"), dict)

    filter_state = state["filterState"]

    if expected_value is None:
        assert "doz" not in filter_state
    else:
        assert filter_state["doz"] == {"value": expected_value}
        assert isinstance(filter_state["doz"]["value"], str)


@pytest.mark.parametrize("scenario,expected_value", SCENARIOS.items())
def test_expected_output_matches_scenario(scenario, expected_value):
    expected = read_json(ROOT / scenario / "expected_output.json")

    assert expected["route"] == ROUTE

    if expected_value is None:
        assert expected["filter_state"] == {}
        assert "doz" not in expected["filter_state"]
    else:
        assert expected["filter_state"] == {
            "doz": {"value": expected_value}
        }
        assert isinstance(
            expected["filter_state"]["doz"]["value"],
            str,
        )


@pytest.mark.parametrize("scenario,expected_value", SCENARIOS.items())
def test_actual_output_exists(scenario, expected_value):
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert actual["route"] == ROUTE

    if expected_value is None:
        assert actual["filter_state"] == {}
    else:
        assert actual["filter_state"] == {
            "doz": {"value": expected_value}
        }
        assert isinstance(actual["filter_state"]["doz"]["value"], str)


@pytest.mark.parametrize("scenario,expected_value", SCENARIOS.items())
def test_actual_matches_expected(scenario, expected_value):
    expected = read_json(ROOT / scenario / "expected_output.json")
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert actual == expected


@pytest.mark.parametrize("scenario,expected_value", SCENARIOS.items())
def test_output_contains_only_scoped_filter(scenario, expected_value):
    actual = read_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    filter_state = actual["filter_state"]

    if expected_value is None:
        assert filter_state == {}
    else:
        assert list(filter_state.keys()) == ["doz"]
