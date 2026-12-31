import json
import sys
from pathlib import Path
from urllib.parse import urlparse

import pytest


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[3]

sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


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


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_exists(scenario):
    assert (BASE_DIR / scenario / "source_url.txt").is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_exists(scenario):
    assert (BASE_DIR / scenario / "expected_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_exists(scenario):
    assert (BASE_DIR / scenario / "actual_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_is_not_empty(scenario):
    source = BASE_DIR / scenario / "source_url.txt"
    assert source.read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_is_valid_json(scenario):
    expected = load_json(BASE_DIR / scenario / "expected_output.json")
    assert isinstance(expected, dict)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_is_valid_json(scenario):
    actual = load_json(BASE_DIR / scenario / "actual_output.json")
    assert isinstance(actual, dict)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_adapter_output_matches_expected(scenario):
    scenario_dir = BASE_DIR / scenario

    url = (scenario_dir / "source_url.txt").read_text(
        encoding="utf-8"
    ).strip()

    expected = load_json(scenario_dir / "expected_output.json")
    actual = load_json(scenario_dir / "actual_output.json")
    adapter_output = extract_search_query_state(url)

    assert adapter_output == expected
    assert actual == expected


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_route_is_sale(scenario):
    source = BASE_DIR / scenario / "source_url.txt"
    url = source.read_text(encoding="utf-8").strip()

    parsed = urlparse(url)

    assert parsed.path == "/homes/for_sale/"


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_time_on_zillow_value(scenario, expected_value):
    expected = load_json(
        BASE_DIR / scenario / "expected_output.json"
    )

    filter_state = expected["filterState"]

    if expected_value is None:
        assert "doz" not in filter_state
    else:
        assert "doz" in filter_state
        assert filter_state["doz"]["value"] == expected_value


@pytest.mark.parametrize("scenario, expected_value", SCENARIOS.items())
def test_selected_duration_is_string(scenario, expected_value):
    if expected_value is None:
        pytest.skip("Any does not have a selected duration.")

    actual = load_json(
        BASE_DIR / scenario / "actual_output.json"
    )

    value = actual["filterState"]["doz"]["value"]

    assert isinstance(value, str)
    assert value == expected_value


def test_any_omits_doz_entirely():
    actual = load_json(
        BASE_DIR / "any" / "actual_output.json"
    )

    assert "doz" not in actual["filterState"]


def test_all_scenarios_are_present():
    for scenario in SCENARIOS:
        assert (BASE_DIR / scenario).is_dir()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))