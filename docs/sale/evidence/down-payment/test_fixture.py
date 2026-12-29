import json
import re
from pathlib import Path

import pytest


EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"


def scenario_directories() -> list[Path]:
    paths = [
        path.parent
        for path in EVIDENCE_DIR.glob("*/source_url.txt")
        if path.parent.is_dir()
    ]

    def sort_key(path: Path) -> tuple[int, int | str]:
        name = path.name
        if name == "no-down-payment":
            return (0, 0)
        if name == "10m+":
            return (2, 10_000_000)
        if name.isdigit():
            return (1, int(name))
        return (3, name)

    return sorted(paths, key=sort_key)


SCENARIOS = tuple(path.name for path in scenario_directories())


def expected_mcdp_value(scenario: str) -> int | None:
    if scenario == "no-down-payment":
        return None

    if scenario == "10m+":
        return 10_000_000

    if re.fullmatch(r"\d+", scenario):
        return int(scenario)

    raise ValueError(f"Unrecognized scenario folder: {scenario!r}")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def expected_path(scenario: str) -> Path:
    return EVIDENCE_DIR / scenario / "expected_output.json"


def actual_path(scenario: str) -> Path:
    return (
        EVIDENCE_DIR
        / scenario
        / "fixture"
        / "actual_output.json"
    )


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_exists(scenario):
    path = EVIDENCE_DIR / scenario / "source_url.txt"
    assert path.is_file()
    assert path.read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_output_exists(scenario):
    path = expected_path(scenario)
    assert path.is_file(), f"Missing {path}"
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_exists(scenario):
    path = actual_path(scenario)
    assert path.is_file(), f"Missing {path}"
    assert path.stat().st_size > 0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_route(scenario):
    path = expected_path(scenario)
    if not path.is_file():
        pytest.skip("Expected output has not been generated")

    output = read_json(path)
    assert output["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_mcdp_state(scenario):
    path = expected_path(scenario)
    if not path.is_file():
        pytest.skip("Expected output has not been generated")

    output = read_json(path)
    filter_state = output["filter_state"]
    value = expected_mcdp_value(scenario)

    if value is None:
        assert "mcdp" not in filter_state
    else:
        assert filter_state["mcdp"] == {"value": value}


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_expected_contains_only_down_payment_filter(scenario):
    path = expected_path(scenario)
    if not path.is_file():
        pytest.skip("Expected output has not been generated")

    output = read_json(path)
    value = expected_mcdp_value(scenario)

    if value is None:
        assert output["filter_state"] == {}
    else:
        assert set(output["filter_state"]) == {"mcdp"}


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_matches_expected(scenario):
    expected_file = expected_path(scenario)
    actual_file = actual_path(scenario)

    if not expected_file.is_file() or not actual_file.is_file():
        pytest.skip("Expected or actual output is not available")

    expected = read_json(expected_file)
    actual = read_json(actual_file)

    assert actual == expected


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_mcdp_state(scenario):
    path = actual_path(scenario)
    if not path.is_file():
        pytest.skip("Actual output has not been generated")

    output = read_json(path)
    filter_state = output["filter_state"]
    value = expected_mcdp_value(scenario)

    if value is None:
        assert "mcdp" not in filter_state
    else:
        assert filter_state["mcdp"] == {"value": value}


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_contains_only_down_payment_filter(scenario):
    path = actual_path(scenario)
    if not path.is_file():
        pytest.skip("Actual output has not been generated")

    output = read_json(path)
    value = expected_mcdp_value(scenario)

    if value is None:
        assert output["filter_state"] == {}
    else:
        assert set(output["filter_state"]) == {"mcdp"}