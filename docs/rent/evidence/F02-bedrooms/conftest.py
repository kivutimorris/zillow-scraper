"""Shared helpers for F02 Rent Bedrooms evidence tests.

Fixture tests parse the supplied Zillow URLs offline. They do not verify
live Zillow UI selection or browser behavior.
"""

from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import urlparse

import pytest

# Add the repository root so the shared filter package is importable.
REPO_ROOT = Path(__file__).resolve().parents[4]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


F02_ROOT = Path(__file__).resolve().parent
SCENARIO_NAMES = (
    "no-selection",
    "studio-plus",
    "1-plus",
    "2-plus",
    "3-plus",
    "4-plus",
    "5-plus",
)


def _read_json(path: Path) -> dict[str, Any]:
    """Read a JSON file and require its top-level value to be an object."""
    if not path.is_file():
        raise FileNotFoundError(f"Required JSON file was not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}")

    return data


def load_scenario(scenario_dir: str | Path) -> dict[str, Any]:
    """Load and validate one F02 scenario's input and expected output."""
    directory = Path(scenario_dir)

    if not directory.is_absolute():
        directory = F02_ROOT / directory

    input_data = _read_json(directory / "input.json")
    expected_output = _read_json(directory / "expected_output.json")

    scenario_id = input_data.get("scenario_id")
    if not isinstance(scenario_id, str) or not scenario_id:
        raise ValueError(f"Missing or invalid scenario_id in {directory}")

    if expected_output.get("scenario_id") != scenario_id:
        raise ValueError(
            f"Scenario ID mismatch in {directory}: "
            f"input={scenario_id!r}, "
            f"expected={expected_output.get('scenario_id')!r}"
        )

    expected_filter_state = input_data.get("expected_filter_state")
    expected_beds = (
        expected_filter_state.get("beds")
        if isinstance(expected_filter_state, Mapping)
        else None
    )
    if not isinstance(expected_beds, Mapping):
        raise ValueError(
            f"expected_filter_state.beds must be an object in {directory}"
        )

    beds_present = expected_beds.get("present")
    if type(beds_present) is not bool:
        raise ValueError(
            f"expected_filter_state.beds.present must be boolean in {directory}"
        )

    if beds_present:
        if "min" not in expected_beds:
            raise ValueError(
                f"Expected beds.min is missing in {directory}"
            )
        if type(expected_beds["min"]) is not int:
            raise ValueError(
                f"Expected beds.min must be an integer in {directory}"
            )
    elif "min" in expected_beds:
        raise ValueError(
            f"beds.min must not be specified when beds is absent in {directory}"
        )

    if not isinstance(expected_output.get("filter_state"), Mapping):
        raise ValueError(
            f"expected_output.filter_state must be an object in {directory}"
        )

    if not isinstance(expected_output.get("outer_state"), Mapping):
        raise ValueError(
            f"expected_output.outer_state must be an object in {directory}"
        )

    return {
        "scenario_dir": directory,
        "scenario_id": scenario_id,
        "input": input_data,
        "expected_output": expected_output,
    }


def load_source_url(
    scenario_dir: str | Path,
    input_data: Mapping[str, Any] | None = None,
) -> str:
    """Load the original user-supplied Zillow URL without reconstructing it."""
    directory = Path(scenario_dir)

    if not directory.is_absolute():
        directory = F02_ROOT / directory

    if input_data is None:
        input_data = _read_json(directory / "input.json")

    filename = input_data.get("source_url_file")
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError(
            f"Invalid source_url_file in {directory / 'input.json'}"
        )

    source_path = directory / filename
    if not source_path.is_file():
        raise FileNotFoundError(
            f"Source URL file was not found: {source_path}"
        )

    url = source_path.read_text(encoding="utf-8").strip()
    if not url:
        raise ValueError(f"Source URL file is empty: {source_path}")

    return url


def validate_rent_url(url: str) -> None:
    """Require a Zillow Rent search URL for this evidence group."""
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported URL scheme: {parsed.scheme!r}")

    if parsed.netloc.lower() not in {"zillow.com", "www.zillow.com"}:
        raise ValueError(f"Expected a Zillow URL, got {parsed.netloc!r}")

    if parsed.path.rstrip("/") != "/homes/for_rent":
        raise ValueError(
            f"Expected Zillow Rent path '/homes/for_rent/', got {parsed.path!r}"
        )

    if "searchQueryState=" not in parsed.query:
        raise ValueError("Zillow Rent URL is missing searchQueryState")


def parse_zillow_url(url: str) -> dict[str, Any]:
    """Decode searchQueryState using the repository's shared URL adapter."""
    validate_rent_url(url)
    state = extract_search_query_state(url)

    if not isinstance(state, Mapping):
        raise TypeError("The URL adapter must return a mapping")

    return dict(state)


def extract_bedroom_state(
    search_query_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Extract filterState.beds while preserving key presence and its value."""
    if not isinstance(search_query_state, Mapping):
        raise TypeError("search_query_state must be a mapping")

    filter_state = search_query_state.get("filterState", {})
    if not isinstance(filter_state, Mapping):
        raise ValueError("searchQueryState.filterState must be an object")

    beds_present = "beds" in filter_state
    beds_value = deepcopy(filter_state["beds"]) if beds_present else None

    return {
        "beds_present": beds_present,
        "beds": beds_value,
    }


def compare_bedroom_state(
    search_query_state: Mapping[str, Any],
    expected_filter_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Compare beds presence and minimum value/type against expected state."""
    if not isinstance(expected_filter_state, Mapping):
        raise TypeError("expected_filter_state must be a mapping")

    expected_beds = expected_filter_state.get("beds")
    if not isinstance(expected_beds, Mapping):
        raise ValueError("expected_filter_state.beds must be an object")

    expected_present = expected_beds.get("present")
    if type(expected_present) is not bool:
        raise ValueError("expected_filter_state.beds.present must be boolean")

    actual = extract_bedroom_state(search_query_state)
    actual_present = actual["beds_present"]
    actual_beds = actual["beds"]

    presence_matches = actual_present is expected_present
    min_present_matches = True
    min_value_matches = True
    min_type_matches = True
    unexpected_bed_keys_match = True
    actual_min = None
    actual_min_type = None

    if expected_present:
        if not isinstance(actual_beds, Mapping):
            min_present_matches = False
            min_value_matches = False
            min_type_matches = False
            unexpected_bed_keys_match = False
        else:
            min_present_matches = "min" in actual_beds
            if min_present_matches:
                actual_min = actual_beds["min"]
                actual_min_type = type(actual_min).__name__
                expected_min = expected_beds["min"]
                min_type_matches = type(actual_min) is int
                min_value_matches = (
                    min_type_matches and actual_min == expected_min
                )
            else:
                min_value_matches = False
                min_type_matches = False

            # The confirmed numeric F02 URL representation contains only min.
            unexpected_bed_keys_match = set(actual_beds.keys()) == {"min"}

    checks = {
        "beds_present_matches": presence_matches,
        "min_present_matches": min_present_matches,
        "min_value_matches": min_value_matches,
        "min_type_matches": min_type_matches,
        "unexpected_bed_keys_match": unexpected_bed_keys_match,
    }

    return {
        "actual": actual,
        "expected": deepcopy(dict(expected_beds)),
        "actual_min": actual_min,
        "actual_min_type": actual_min_type,
        "checks": checks,
        "passed": all(checks.values()),
    }


def _write_json(
    path: Path,
    data: Mapping[str, Any],
    *,
    overwrite: bool = False,
) -> Path:
    """Write JSON atomically; allow identical repeat runs without data loss."""
    serialized = json.dumps(data, indent=2, ensure_ascii=False) + "\n"

    if path.exists() and not overwrite:
        existing = path.read_text(encoding="utf-8")
        if existing == serialized:
            return path
        raise FileExistsError(
            f"Refusing to replace different existing evidence: {path}. "
            "Review it and explicitly use overwrite=True if replacement "
            "is intended."
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(serialized, encoding="utf-8")
    temporary_path.replace(path)

    return path


def save_actual_output(
    scenario_dir: str | Path,
    actual_output: Mapping[str, Any],
    *,
    test_type: str = "fixture",
    overwrite: bool = False,
) -> Path:
    """Save actual_output.json under the scenario's fixture or live folder."""
    if test_type not in {"fixture", "live"}:
        raise ValueError("test_type must be 'fixture' or 'live'")

    directory = Path(scenario_dir)
    if not directory.is_absolute():
        directory = F02_ROOT / directory

    return _write_json(
        directory / test_type / "actual_output.json",
        actual_output,
        overwrite=overwrite,
    )


@pytest.fixture
def f02_scenario_dirs() -> list[Path]:
    """Return the seven F02 scenario directories in a stable order."""
    return [F02_ROOT / name for name in SCENARIO_NAMES]
