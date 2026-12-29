"""Pytest checks for Sale HOA-fees URL-state evidence."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

EVIDENCE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = Path(__file__).resolve().parents[4]
ROUTE = "/homes/for_sale/"
HOA_KEYS = {"hoa", "nohoa"}
EXPECTED_SCENARIO_COUNT = 30

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state  # noqa: E402


def discover_scenarios() -> list[Path]:
    scenarios: list[Path] = []
    for child in sorted(EVIDENCE_ROOT.iterdir()):
        if not child.is_dir() or child.name == "fixture":
            continue
        if child.name == "incomplete-hoa-data":
            scenarios.extend(
                path for path in sorted(child.iterdir()) if path.is_dir()
            )
        else:
            scenarios.append(child)
    return scenarios


SCENARIOS = sorted(
    path
    for path in EVIDENCE_ROOT.rglob("*")
    if path.is_dir()
    and path.name != "__pycache__"
    and (path / "source_url.txt").is_file()
)

def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing JSON file: {path}"
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    assert isinstance(value, dict), f"Expected a JSON object: {path}"
    return value


def read_source_url(scenario_dir: Path) -> str:
    source_file = scenario_dir / "source_url.txt"
    assert source_file.is_file(), f"Missing source URL: {source_file}"
    return source_file.read_text(encoding="utf-8").strip()


@pytest.fixture(params=SCENARIOS, ids=lambda path: str(path.relative_to(EVIDENCE_ROOT)))
def scenario_dir(request: pytest.FixtureRequest) -> Path:
    return request.param


def test_expected_number_of_scenarios() -> None:
    assert len(SCENARIOS) == EXPECTED_SCENARIO_COUNT


def test_source_url_is_valid_zillow_sale_route(scenario_dir: Path) -> None:
    url = read_source_url(scenario_dir)
    parsed = urlparse(url)

    assert parsed.scheme == "https"
    assert parsed.netloc.lower() in {"zillow.com", "www.zillow.com"}
    assert parsed.path == ROUTE

    query_values = parse_qs(parsed.query, keep_blank_values=True)
    assert len(query_values.get("searchQueryState", [])) == 1


def test_expected_output_schema(scenario_dir: Path) -> None:
    expected = read_json(scenario_dir / "expected_output.json")

    assert set(expected) == {"route", "filter_state"}
    assert expected["route"] == ROUTE
    assert isinstance(expected["filter_state"], dict)
    assert set(expected["filter_state"]).issubset(HOA_KEYS)


def test_actual_output_schema(scenario_dir: Path) -> None:
    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert set(actual) == {"route", "filter_state"}
    assert actual["route"] == ROUTE
    assert isinstance(actual["filter_state"], dict)
    assert set(actual["filter_state"]).issubset(HOA_KEYS)


def test_actual_output_matches_expected(scenario_dir: Path) -> None:
    expected = read_json(scenario_dir / "expected_output.json")
    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )

    assert actual == expected


def test_actual_output_matches_adapter_hoa_state(scenario_dir: Path) -> None:
    url = read_source_url(scenario_dir)
    adapter_result = extract_search_query_state(url)

    assert isinstance(adapter_result, dict)
    adapter_filter_state = adapter_result.get("filterState")
    assert isinstance(adapter_filter_state, dict)

    adapter_hoa_state = {
        key: adapter_filter_state[key]
        for key in ("hoa", "nohoa")
        if key in adapter_filter_state
    }

    actual = read_json(
        scenario_dir / "fixture" / "actual_output.json"
    )
    assert actual["filter_state"] == adapter_hoa_state


@pytest.mark.parametrize("group_name", ["standard", "incomplete-hoa-data"])
def test_group_contains_fifteen_scenarios(group_name: str) -> None:
    if group_name == "standard":
        group_dir = EVIDENCE_ROOT
        scenario_dirs = [
            path
            for path in group_dir.iterdir()
            if path.is_dir()
            and path.name != "incomplete-hoa-data"
            and (path / "source_url.txt").is_file()
        ]
    else:
        group_dir = EVIDENCE_ROOT / group_name
        scenario_dirs = [
            path
            for path in group_dir.iterdir()
            if path.is_dir()
            and (path / "source_url.txt").is_file()
        ]

    assert len(scenario_dirs) == 15


def test_any_scenario_has_no_hoa_keys(scenario_dir: Path) -> None:
    if scenario_dir.name != "any":
        pytest.skip("Only applies to the any scenario.")

    expected = read_json(scenario_dir / "expected_output.json")
    assert expected["filter_state"] == {}


def test_incomplete_group_omits_nohoa_key(scenario_dir: Path) -> None:
    if scenario_dir.parent.name != "incomplete-hoa-data":
        pytest.skip("Only applies to incomplete HOA-data scenarios.")

    expected = read_json(scenario_dir / "expected_output.json")
    assert "nohoa" not in expected["filter_state"]


def test_standard_fee_scenarios_include_nohoa_false(scenario_dir: Path) -> None:
    if scenario_dir.parent.name == "incomplete-hoa-data":
        pytest.skip("Only applies to standard fee scenarios.")
    if scenario_dir.name == "any":
        pytest.skip("The any scenario has no HOA keys.")

    expected = read_json(scenario_dir / "expected_output.json")
    assert expected["filter_state"].get("nohoa") == {"value": False}
