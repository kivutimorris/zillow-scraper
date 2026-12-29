import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

EXPECTED_ROUTE = "/homes/for_sale/"

LISTING_KEYS = ("fsba", "fsbo", "nc", "fore", "auc", "pf", "pmf")
ORDINARY_KEYS = ("fsba", "fsbo", "nc", "fore", "auc")

OMITTED_KEY_BY_SCENARIO = {
    "agent-listed": "fsba",
    "owner-posted": "fsbo",
    "new-construction": "nc",
    "foreclosures": "fore",
    "auctions": "auc",
}

TRUE_FLAG_BY_SCENARIO = {
    "pre-foreclosures": "pf",
    "foreclosed": "pmf",
}

SCENARIO_NAMES = (
    "agent-listed",
    "owner-posted",
    "new-construction",
    "foreclosures",
    "pre-foreclosures",
    "auctions",
    "foreclosed",
)


def expected_filter_state(scenario):
    if scenario in OMITTED_KEY_BY_SCENARIO:
        omitted_key = OMITTED_KEY_BY_SCENARIO[scenario]
        return {
            key: {"value": False}
            for key in ORDINARY_KEYS
            if key != omitted_key
        }

    if scenario in TRUE_FLAG_BY_SCENARIO:
        true_key = TRUE_FLAG_BY_SCENARIO[scenario]
        result = {key: {"value": False} for key in ORDINARY_KEYS}
        result[true_key] = {"value": True}
        return result

    raise KeyError(f"Unknown listing-type scenario: {scenario}")


EVIDENCE_DIR = Path(__file__).resolve().parent


def scenario_dir(name):
    return EVIDENCE_DIR / name


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_source_url(name):
    return (scenario_dir(name) / "source_url.txt").read_text(
        encoding="utf-8"
    ).strip()


def read_expected(name):
    return read_json(scenario_dir(name) / "expected_output.json")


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
    assert parts.netloc.lower() in {"www.zillow.com", "zillow.com"}
    assert parts.path == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_source_url_has_exact_listing_type_state(scenario):
    query = parse_qs(
        urlsplit(read_source_url(scenario)).query,
        keep_blank_values=True,
    )
    values = query.get("searchQueryState", [])
    assert len(values) == 1

    state = json.loads(values[0])
    filter_state = state.get("filterState", {})
    assert isinstance(filter_state, dict)

    captured = {
        key: filter_state[key]
        for key in LISTING_KEYS
        if key in filter_state
    }
    assert captured == expected_filter_state(scenario)


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_exists(scenario):
    assert (scenario_dir(scenario) / "expected_output.json").is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_expected_output_contains_exact_listing_type_state(scenario):
    assert read_expected(scenario) == {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state(scenario),
    }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_exists(scenario):
    assert (
        scenario_dir(scenario) / "fixture" / "actual_output.json"
    ).is_file()


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_matches_expected(scenario):
    assert read_actual(scenario) == read_expected(scenario)


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_actual_output_contains_exact_listing_type_state(scenario):
    assert read_actual(scenario) == {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state(scenario),
    }


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_ordinary_listing_type_omits_selected_key(scenario):
    if scenario not in {
        "agent-listed",
        "owner-posted",
        "new-construction",
        "foreclosures",
        "auctions",
    }:
        pytest.skip("special listing type uses an explicit true flag")

    selected_key = {
        "agent-listed": "fsba",
        "owner-posted": "fsbo",
        "new-construction": "nc",
        "foreclosures": "fore",
        "auctions": "auc",
    }[scenario]

    actual_keys = set(read_expected(scenario)["filter_state"])
    assert selected_key not in actual_keys


@pytest.mark.parametrize("scenario", SCENARIO_NAMES)
def test_explicit_false_values_are_booleans(scenario):
    filter_state = read_expected(scenario)["filter_state"]
    for key, value in filter_state.items():
        if key in ORDINARY_KEYS:
            assert value == {"value": False}
            assert type(value["value"]) is bool


@pytest.mark.parametrize("scenario", tuple(TRUE_FLAG_BY_SCENARIO))
def test_special_listing_type_true_value_is_boolean(scenario):
    true_key = TRUE_FLAG_BY_SCENARIO[scenario]
    value = read_expected(scenario)["filter_state"][true_key]
    assert value == {"value": True}
    assert type(value["value"]) is bool
