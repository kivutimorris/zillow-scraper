import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "any": None,
    "1-plus": 1,
    "1.5-plus": 1.5,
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


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_exists(scenario):
    assert (scenario_dir(scenario) / "source_url.txt").is_file()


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
def test_source_url_bathrooms_state(scenario):
    query = parse_qs(urlsplit(read_source_url(scenario)).query)

    assert len(query.get("searchQueryState", [])) == 1

    search_state = json.loads(query["searchQueryState"][0])
    filter_state = search_state.get("filterState", {})

    expected_minimum = SCENARIOS[scenario]

    if expected_minimum is None:
        assert "baths" not in filter_state
    else:
        captured_baths = filter_state["baths"]

        assert captured_baths == {"min": expected_minimum}
        assert type(captured_baths["min"]) in (int, float)


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_exists(scenario):
    assert (
        scenario_dir(scenario) / "expected_output.json"
    ).is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_contains_only_bathrooms_state(scenario):
    expected_minimum = SCENARIOS[scenario]

    expected_filter_state = (
        {}
        if expected_minimum is None
        else {"baths": {"min": expected_minimum}}
    )

    assert read_expected(scenario) == {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state,
    }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_fractional_bathroom_value_is_numeric(scenario):
    if scenario != "1.5-plus":
        pytest.skip("Only applicable to the fractional bathroom scenario")

    value = read_expected(scenario)["filter_state"]["baths"]["min"]

    assert value == 1.5
    assert type(value) is float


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
def test_actual_output_contains_only_bathrooms_state(scenario):
    expected_minimum = SCENARIOS[scenario]

    expected_filter_state = (
        {}
        if expected_minimum is None
        else {"baths": {"min": expected_minimum}}
    )

    assert read_actual(scenario) == {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state,
    }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_fractional_bathroom_value_is_numeric(scenario):
    if scenario != "1.5-plus":
        pytest.skip("Only applicable to the fractional bathroom scenario")

    value = read_actual(scenario)["filter_state"]["baths"]["min"]

    assert value == 1.5
    assert type(value) is float