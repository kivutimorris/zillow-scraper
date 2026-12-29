import json
from pathlib import Path

import pytest


EVIDENCE_DIR = Path(__file__).resolve().parent

EXPECTED = {
    "max-only": {"max": 10000},
    "min-only": {"min": 10000},
    "min-and-max": {"max": 10000, "min": 5000},
}

EXPECTED_ROUTE = "/homes/for_sale/"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("scenario", EXPECTED)
def test_source_url_exists(scenario):
    path = EVIDENCE_DIR / scenario / "source_url.txt"
    assert path.is_file()
    assert path.read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("scenario", EXPECTED)
def test_expected_output_exists(scenario):
    path = EVIDENCE_DIR / scenario / "expected_output.json"
    assert path.is_file(), f"Missing {path}"
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario", EXPECTED)
def test_actual_output_exists(scenario):
    path = (
        EVIDENCE_DIR
        / scenario
        / "fixture"
        / "actual_output.json"
    )
    assert path.is_file(), f"Missing {path}"
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario", EXPECTED)
def test_expected_route(scenario):
    path = EVIDENCE_DIR / scenario / "expected_output.json"
    if not path.is_file():
        pytest.skip("Expected output has not been generated")

    output = read_json(path)
    assert output["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", EXPECTED)
def test_expected_price_state(scenario):
    path = EVIDENCE_DIR / scenario / "expected_output.json"
    if not path.is_file():
        pytest.skip("Expected output has not been generated")

    output = read_json(path)
    assert output["filter_state"]["price"] == EXPECTED[scenario]


@pytest.mark.parametrize("scenario", EXPECTED)
def test_actual_matches_expected(scenario):
    expected_path = EVIDENCE_DIR / scenario / "expected_output.json"
    actual_path = (
        EVIDENCE_DIR
        / scenario
        / "fixture"
        / "actual_output.json"
    )

    if not expected_path.is_file() or not actual_path.is_file():
        pytest.skip("Expected or actual output is not available")

    expected = read_json(expected_path)
    actual = read_json(actual_path)

    assert actual == expected


@pytest.mark.parametrize("scenario", EXPECTED)
def test_actual_price_state(scenario):
    path = (
        EVIDENCE_DIR
        / scenario
        / "fixture"
        / "actual_output.json"
    )

    if not path.is_file():
        pytest.skip("Actual output has not been generated")

    output = read_json(path)
    assert output["filter_state"]["price"] == EXPECTED[scenario]