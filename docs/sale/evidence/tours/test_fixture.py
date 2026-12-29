import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from create_expected_outputs import (
    EVIDENCE_DIR,
    EXPECTED,
    TOUR_KEYS,
)
from filter.functions.url_state_adapter import extract_search_query_state


SCENARIOS = tuple(EXPECTED)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_exists_and_is_valid(scenario):
    source = EVIDENCE_DIR / scenario / "source_url.txt"

    assert source.is_file()
    assert source.stat().st_size > 0

    url = source.read_text(encoding="utf-8-sig").strip()
    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.netloc == "www.zillow.com"
    assert parsed.path == EXPECTED[scenario]["route"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_exists(scenario):
    path = EVIDENCE_DIR / scenario / "expected_output.json"

    assert path.is_file()
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_exists(scenario):
    path = (
        EVIDENCE_DIR / scenario / "fixture" / "actual_output.json"
    )

    assert path.is_file()
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_matches_independent_observation(scenario):
    path = EVIDENCE_DIR / scenario / "expected_output.json"
    expected = read_json(path)

    assert expected == EXPECTED[scenario]
    assert expected["route"] == EXPECTED[scenario]["route"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_matches_expected(scenario):
    expected_path = EVIDENCE_DIR / scenario / "expected_output.json"
    actual_path = (
        EVIDENCE_DIR / scenario / "fixture" / "actual_output.json"
    )

    expected = read_json(expected_path)
    actual = read_json(actual_path)

    assert actual == expected


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_adapter_matches_expected(scenario):
    source = EVIDENCE_DIR / scenario / "source_url.txt"
    url = source.read_text(encoding="utf-8-sig").strip()

    state = extract_search_query_state(url)
    observed = state.get("filterState", {})

    actual_tours = {
        key: value for key, value in observed.items()
        if key in TOUR_KEYS
    }

    assert actual_tours == EXPECTED[scenario]["filter_state"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_omitted_keys_remain_omitted(scenario):
    expected = EXPECTED[scenario]["filter_state"]
    actual_path = (
        EVIDENCE_DIR / scenario / "fixture" / "actual_output.json"
    )
    actual = read_json(actual_path)["filter_state"]

    for key in TOUR_KEYS:
        if key not in expected:
            assert key not in actual