import json
import sys
from pathlib import Path

import pytest


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[3]

sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


SOURCE_URL = BASE_DIR / "source_url.txt"
EXPECTED_OUTPUT = BASE_DIR / "expected_output.json"
ACTUAL_OUTPUT = BASE_DIR / "actual_output.json"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_source_url_exists():
    assert SOURCE_URL.is_file()


def test_expected_output_exists():
    assert EXPECTED_OUTPUT.is_file()


def test_actual_output_exists():
    assert ACTUAL_OUTPUT.is_file()


def test_source_url_is_not_empty():
    url = SOURCE_URL.read_text(encoding="utf-8").strip()
    assert url


def test_expected_output_is_valid_json():
    expected = load_json(EXPECTED_OUTPUT)
    assert isinstance(expected, dict)


def test_actual_output_is_valid_json():
    actual = load_json(ACTUAL_OUTPUT)
    assert isinstance(actual, dict)


def test_adapter_output_matches_expected():
    url = SOURCE_URL.read_text(encoding="utf-8").strip()

    expected = load_json(EXPECTED_OUTPUT)
    actual = load_json(ACTUAL_OUTPUT)
    adapter_output = extract_search_query_state(url)

    assert adapter_output == expected
    assert actual == expected


def test_price_reduction_is_enabled():
    expected = load_json(EXPECTED_OUTPUT)

    assert (
        expected["filterState"]["onlyPriceReduction"]["value"]
        is True
    )


def test_price_reduction_value_is_boolean():
    expected = load_json(EXPECTED_OUTPUT)

    value = expected["filterState"]["onlyPriceReduction"]["value"]

    assert isinstance(value, bool)


def test_price_reduction_filter_is_present():
    actual = load_json(ACTUAL_OUTPUT)

    assert "onlyPriceReduction" in actual["filterState"]


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))