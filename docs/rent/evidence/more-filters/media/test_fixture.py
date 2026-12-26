import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from filter.functions.url_state_adapter import extract_search_query_state
from generate_outputs import FILTER_KEY, ROUTE, SCENARIOS, load_json


ROOT = Path(__file__).resolve().parent


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_required_evidence_files_exist(scenario, expected_value):
    scenario_dir = ROOT / scenario

    assert (scenario_dir / "source_url.txt").is_file()
    assert (scenario_dir / "expected_output.json").is_file()
    assert (scenario_dir / "fixture" / "actual_output.json").is_file()


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_source_url_uses_https_zillow_and_expected_route(scenario, expected_value):
    url = (ROOT / scenario / "source_url.txt").read_text(
        encoding="utf-8-sig"
    ).strip()

    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.hostname in {"www.zillow.com", "zillow.com"}
    assert parsed.path == ROUTE
    assert parsed.query


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_source_url_filter_state_matches_scenario(scenario, expected_value):
    url = (ROOT / scenario / "source_url.txt").read_text(
        encoding="utf-8-sig"
    ).strip()

    state = extract_search_query_state(url)

    assert isinstance(state, dict)
    assert isinstance(state.get("filterState"), dict)

    filter_state = state["filterState"]

    if expected_value is None:
        assert FILTER_KEY not in filter_state
    else:
        assert filter_state.get(FILTER_KEY) == expected_value


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_expected_output_matches_scenario(scenario, expected_value):
    expected = load_json(ROOT / scenario / "expected_output.json")

    assert expected["route"] == ROUTE

    if expected_value is None:
        assert expected["filter_state"] == {}
        assert FILTER_KEY not in expected["filter_state"]
    else:
        assert expected["filter_state"] == {
            FILTER_KEY: expected_value
        }


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_actual_output_matches_expected(scenario, expected_value):
    scenario_dir = ROOT / scenario

    expected = load_json(scenario_dir / "expected_output.json")
    actual = load_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert actual == expected


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_actual_output_uses_expected_route(scenario, expected_value):
    actual = load_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert actual["route"] == ROUTE


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_actual_output_contains_only_confirmed_filter_key(
    scenario, expected_value
):
    actual = load_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert set(actual["filter_state"]).issubset({FILTER_KEY})


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_checked_scenario_records_true_value(scenario, expected_value):
    if expected_value is None:
        pytest.skip("Not applicable to the unchecked scenario.")

    actual = load_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert actual["filter_state"] == {
        FILTER_KEY: {"value": True}
    }


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_unchecked_scenario_omits_filter_key(scenario, expected_value):
    if expected_value is not None:
        pytest.skip("Not applicable to the checked scenario.")

    actual = load_json(
        ROOT / scenario / "fixture" / "actual_output.json"
    )

    assert FILTER_KEY not in actual["filter_state"]
    assert actual["filter_state"] == {}