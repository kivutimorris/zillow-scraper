import json
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_ROOT = Path(__file__).resolve().parent

EXPECTED_ROUTE = "/homes/recently_sold/"
FILTER_KEY = "onlyPriceReduction"

import sys

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


SOURCE_PATH = EVIDENCE_ROOT / "source_url.txt"
EXPECTED_PATH = EVIDENCE_ROOT / "expected_output.json"
ACTUAL_PATH = EVIDENCE_ROOT / "fixture" / "actual_output.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_source_url() -> str:
    return SOURCE_PATH.read_text(encoding="utf-8").strip()


def test_source_url_exists():
    assert SOURCE_PATH.is_file()


def test_expected_output_exists():
    assert EXPECTED_PATH.is_file()


def test_actual_output_exists():
    assert ACTUAL_PATH.is_file()


def test_source_url_is_nonempty():
    assert read_source_url()


def test_source_url_uses_https():
    assert urlsplit(read_source_url()).scheme == "https"


def test_source_url_uses_zillow_host():
    assert urlsplit(read_source_url()).hostname == "www.zillow.com"


def test_source_url_uses_sold_route():
    assert urlsplit(read_source_url()).path == EXPECTED_ROUTE


def test_source_url_has_exactly_one_search_query_state():
    pairs = parse_qsl(
        urlsplit(read_source_url()).query,
        keep_blank_values=True,
    )
    matches = [value for key, value in pairs if key == "searchQueryState"]

    assert len(matches) == 1


def test_adapter_extracts_price_reduction_as_true():
    state = extract_search_query_state(read_source_url())
    filter_state = state["filterState"]

    assert filter_state[FILTER_KEY] == {"value": True}


def test_expected_output_has_correct_route():
    expected = read_json(EXPECTED_PATH)

    assert expected["route"] == EXPECTED_ROUTE


def test_expected_output_contains_only_price_reduction():
    expected = read_json(EXPECTED_PATH)

    assert set(expected["filter_state"]) == {FILTER_KEY}


def test_expected_price_reduction_is_boolean_true():
    expected = read_json(EXPECTED_PATH)
    value = expected["filter_state"][FILTER_KEY]["value"]

    assert type(value) is bool
    assert value is True


def test_actual_output_has_correct_route():
    actual = read_json(ACTUAL_PATH)

    assert actual["route"] == EXPECTED_ROUTE


def test_actual_output_contains_only_price_reduction():
    actual = read_json(ACTUAL_PATH)

    assert set(actual["filter_state"]) == {FILTER_KEY}


def test_actual_price_reduction_is_boolean_true():
    actual = read_json(ACTUAL_PATH)
    value = actual["filter_state"][FILTER_KEY]["value"]

    assert type(value) is bool
    assert value is True


def test_expected_and_actual_outputs_match():
    expected = read_json(EXPECTED_PATH)
    actual = read_json(ACTUAL_PATH)

    assert actual == expected


def test_actual_output_matches_adapter_state():
    search_state = extract_search_query_state(read_source_url())
    adapter_value = search_state["filterState"][FILTER_KEY]

    actual = read_json(ACTUAL_PATH)

    assert actual["filter_state"][FILTER_KEY] == adapter_value


@pytest.mark.parametrize(
    "unrelated_key",
    [
        "comDest",
        "comTime",
        "comMode",
        "rs",
        "fsba",
        "fsbo",
        "nc",
        "cmsn",
        "auc",
        "fore",
        "pmf",
        "pf",
    ],
)
def test_unrelated_keys_are_excluded(unrelated_key):
    actual = read_json(ACTUAL_PATH)

    assert unrelated_key not in actual["filter_state"]