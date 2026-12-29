import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "any": None,
    "1-plus": 1,
    "2-plus": 2,
    "3-plus": 3,
    "4-plus": 4,
}

SCENARIO_NAMES = list(SCENARIOS)


def scenario_dir(name):
    return EVIDENCE_DIR / name


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(name):
    return (
        scenario_dir(name) / "source_url.txt"
    ).read_text(encoding="utf-8").strip()


def read_expected(name):
    return read_json(
        scenario_dir(name) / "expected_output.json"
    )


def read_actual(name):
    return read_json(
        scenario_dir(name) / "fixture" / "actual_output.json"
    )


def read_source_state(name):
    url = read_source_url(name)
    query = parse_qs(
        urlsplit(url).query,
        keep_blank_values=True,
    )

    values = query.get("searchQueryState", [])
    assert len(values) == 1

    return json.loads(values[0])


def assert_parking_state(state, expected_min):
    filter_state = state.get("filterState")

    assert isinstance(filter_state, dict)

    if expected_min is None:
        assert "parks" not in filter_state
    else:
        assert filter_state.get("parks") == {
            "min": expected_min
        }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_exists(scenario):
    assert (
        scenario_dir(scenario) / "source_url.txt"
    ).is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_uses_sale_route(scenario):
    parts = urlsplit(read_source_url(scenario))

    assert parts.scheme == "https"
    assert parts.netloc.lower() in {
        "www.zillow.com",
        "zillow.com",
    }
    assert parts.path == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_parking_state(scenario):
    state = read_source_state(scenario)
    assert_parking_state(state, SCENARIOS[scenario])


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_exists(scenario):
    assert (
        scenario_dir(scenario) / "expected_output.json"
    ).is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_preserves_complete_state(scenario):
    expected = read_expected(scenario)

    assert expected["route"] == EXPECTED_ROUTE
    assert expected["search_query_state"] == read_source_state(
        scenario
    )


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_parking_state(scenario):
    expected = read_expected(scenario)

    assert_parking_state(
        expected["search_query_state"],
        SCENARIOS[scenario],
    )


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_exists(scenario):
    assert (
        scenario_dir(scenario)
        / "fixture"
        / "actual_output.json"
    ).is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_matches_expected(scenario):
    assert read_actual(scenario) == read_expected(scenario)


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_preserves_complete_state(scenario):
    actual = read_actual(scenario)

    assert actual["route"] == EXPECTED_ROUTE
    assert actual["search_query_state"] == read_source_state(
        scenario
    )


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_parking_state(scenario):
    actual = read_actual(scenario)

    assert_parking_state(
        actual["search_query_state"],
        SCENARIOS[scenario],
    )