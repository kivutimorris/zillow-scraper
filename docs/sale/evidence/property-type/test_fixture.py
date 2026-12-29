import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "all": {},
    "houses": {
        "tow": {"value": False},
        "mf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
    },
    "townhomes": {
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
        "mf": {"value": False},
    },
    "multi-family": {
        "tow": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
    },
    "condos-co-ops": {
        "sf": {"value": False},
        "tow": {"value": False},
        "mf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
        "apa": {"value": False},
    },
    "lots-land": {
        "tow": {"value": False},
        "mf": {"value": False},
        "manu": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
    },
    "apartments": {
        "sf": {"value": False},
        "tow": {"value": False},
        "mf": {"value": False},
        "con": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
    },
    "manufactured": {
        "tow": {"value": False},
        "mf": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
        "land": {"value": False},
    },
}

SCENARIO_NAMES = list(SCENARIOS)
PROPERTY_FLAGS = ("tow", "mf", "land", "manu", "apa", "con", "apco", "sf")


def scenario_dir(name):
    return EVIDENCE_DIR / name


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(name):
    return (scenario_dir(name) / "source_url.txt").read_text(encoding="utf-8").strip()


def read_expected(name):
    return read_json(scenario_dir(name) / "expected_output.json")


def read_actual(name):
    return read_json(scenario_dir(name) / "fixture" / "actual_output.json")


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_exists(scenario):
    assert (scenario_dir(scenario) / "source_url.txt").is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_uses_sale_route(scenario):
    parts = urlsplit(read_source_url(scenario))
    assert parts.scheme == "https"
    assert parts.netloc.lower() in {"www.zillow.com", "zillow.com"}
    assert parts.path == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_property_type_flags(scenario):
    query = parse_qs(urlsplit(read_source_url(scenario)).query, keep_blank_values=True)
    assert len(query.get("searchQueryState", [])) == 1

    state = json.loads(query["searchQueryState"][0])
    filter_state = state.get("filterState", {})
    captured = {key: filter_state[key] for key in PROPERTY_FLAGS if key in filter_state}

    assert captured == SCENARIOS[scenario]


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_exists(scenario):
    assert (scenario_dir(scenario) / "expected_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_contains_only_property_type_flags(scenario):
    assert read_expected(scenario) == {
        "route": EXPECTED_ROUTE,
        "filter_state": SCENARIOS[scenario],
    }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_exists(scenario):
    assert (scenario_dir(scenario) / "fixture" / "actual_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_matches_expected(scenario):
    assert read_actual(scenario) == read_expected(scenario)


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_contains_only_property_type_flags(scenario):
    assert read_actual(scenario) == {
        "route": EXPECTED_ROUTE,
        "filter_state": SCENARIOS[scenario],
    }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_explicit_false_values_are_booleans(scenario):
    for value in read_expected(scenario)["filter_state"].values():
        assert isinstance(value, dict)
        assert value.get("value") is False