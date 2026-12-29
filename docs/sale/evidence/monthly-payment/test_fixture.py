import json
from pathlib import Path

import pytest


EVIDENCE_DIR = Path(__file__).resolve().parent
SCENARIOS = ("max-only", "min-only", "min-and-max")
EXPECTED_ROUTE = "/homes/for_sale/"


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_exists(scenario):
    path = EVIDENCE_DIR / scenario / "source_url.txt"
    assert path.is_file()
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_exists(scenario):
    path = EVIDENCE_DIR / scenario / "expected_output.json"
    assert path.is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_exists(scenario):
    path = EVIDENCE_DIR / scenario / "fixture" / "actual_output.json"
    assert path.is_file()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_route(scenario):
    path = EVIDENCE_DIR / scenario / "expected_output.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_mcp_state(scenario):
    expected = json.loads(
        (EVIDENCE_DIR / scenario / "expected_output.json").read_text(
            encoding="utf-8"
        )
    )
    actual = json.loads(
        (EVIDENCE_DIR / scenario / "fixture" / "actual_output.json").read_text(
            encoding="utf-8"
        )
    )
    assert expected["filter_state"]["mcp"] == actual["filter_state"]["mcp"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_matches_expected(scenario):
    expected = json.loads(
        (EVIDENCE_DIR / scenario / "expected_output.json").read_text(
            encoding="utf-8"
        )
    )
    actual = json.loads(
        (EVIDENCE_DIR / scenario / "fixture" / "actual_output.json").read_text(
            encoding="utf-8"
        )
    )
    assert actual == expected


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_contains_only_mcp_filter(scenario):
    data = json.loads(
        (EVIDENCE_DIR / scenario / "expected_output.json").read_text(
            encoding="utf-8"
        )
    )
    assert set(data["filter_state"]) == {"mcp"}