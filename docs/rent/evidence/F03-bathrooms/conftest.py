"""Offline URL-state fixtures and helpers for Rent Bathrooms (F03).

These tests parse saved Zillow URLs. They do not interact with the live
Zillow website or verify the rendered browser UI.
"""

import json
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import urlparse

import pytest


REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


F03_ROOT = Path(__file__).resolve().parent

SCENARIO_NAMES = (
    "any",
    "1-plus",
    "1.5-plus",
    "2-plus",
    "3-plus",
    "4-plus",
)


def _read_json(path: Path) -> dict[str, Any]:
    """Read a JSON object and reject missing or invalid scenario files."""
    if not path.is_file():
        raise FileNotFoundError(f"Required JSON file does not exist: {path}")

    with path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}")

    return data


def load_scenario(scenario_name: str) -> dict[str, Any]:
    """Load and validate one F03 scenario."""
    if scenario_name not in SCENARIO_NAMES:
        raise ValueError(f"Unknown F03 scenario: {scenario_name}")

    scenario_dir = F03_ROOT / scenario_name
    input_data = _read_json(scenario_dir / "input.json")
    expected_output = _read_json(scenario_dir / "expected_output.json")

    scenario_id = input_data.get("scenario_id")
    if not isinstance(scenario_id, str) or not scenario_id:
        raise ValueError(f"Invalid scenario_id in {scenario_name}/input.json")

    if expected_output.get("scenario_id") != scenario_id:
        raise ValueError(
            f"Scenario ID mismatch in {scenario_name}: "
            f"{scenario_id!r} != {expected_output.get('scenario_id')!r}"
        )

    if input_data.get("filter_id") != "F03":
        raise ValueError(f"{scenario_name}: filter_id must be F03")

    if input_data.get("filter_name") != "Rent Bathrooms":
        raise ValueError(f"{scenario_name}: unexpected filter_name")

    if input_data.get("source_type") != "user_supplied_zillow_url":
        raise ValueError(f"{scenario_name}: unexpected source_type")

    if input_data.get("source_url_file") != "source_url.txt":
        raise ValueError(f"{scenario_name}: source_url_file must be source_url.txt")

    expected_filter_state = input_data.get("expected_filter_state")
    if not isinstance(expected_filter_state, Mapping):
        raise ValueError(f"{scenario_name}: expected_filter_state must be an object")

    expected_baths = expected_filter_state.get("baths")
    if not isinstance(expected_baths, Mapping):
        raise ValueError(f"{scenario_name}: expected_filter_state.baths must be an object")

    present = expected_baths.get("present")
    if not isinstance(present, bool):
        raise ValueError(f"{scenario_name}: baths.present must be boolean")

    if present:
        minimum = expected_baths.get("min")
        if type(minimum) not in (int, float):
            raise ValueError(f"{scenario_name}: baths.min must be numeric")

        if minimum <= 0:
            raise ValueError(f"{scenario_name}: baths.min must be positive")

        if set(expected_baths.keys()) != {"present", "min"}:
            raise ValueError(f"{scenario_name}: unexpected expected baths fields")
    else:
        if "min" in expected_baths:
            raise ValueError(f"{scenario_name}: absent baths must not define min")

        if set(expected_baths.keys()) != {"present"}:
            raise ValueError(f"{scenario_name}: absent baths must only define present")

    expected_output_filter_state = expected_output.get("filter_state")
    if not isinstance(expected_output_filter_state, Mapping):
        raise ValueError(f"{scenario_name}: expected_output.filter_state must be an object")

    if expected_output_filter_state.get("baths") != expected_baths:
        raise ValueError(
            f"{scenario_name}: input and expected_output bathrooms states differ"
        )

    if not isinstance(expected_output.get("outer_state"), Mapping):
        raise ValueError(f"{scenario_name}: expected_output.outer_state must be an object")

    if not isinstance(input_data.get("expected_outer_state"), Mapping):
        raise ValueError(f"{scenario_name}: expected_outer_state must be an object")

    return {
        "scenario_dir": scenario_dir,
        "scenario_id": scenario_id,
        "input": input_data,
        "expected_output": expected_output,
    }


def load_source_url(scenario: dict[str, Any]) -> str:
    """Read the exact saved Zillow URL for a scenario."""
    source_file = scenario["scenario_dir"] / scenario["input"]["source_url_file"]

    if not source_file.is_file():
        raise FileNotFoundError(f"Missing source URL file: {source_file}")

    url = source_file.read_text(encoding="utf-8-sig").strip()
    if not url:
        raise ValueError(f"Source URL is empty: {source_file}")

    return url


def validate_rent_url(url: str) -> None:
    """Require a Zillow Rent search URL containing searchQueryState."""
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Source URL must use HTTP or HTTPS")

    if parsed.netloc.lower() not in ("zillow.com", "www.zillow.com"):
        raise ValueError("Source URL must belong to Zillow")

    if parsed.path.rstrip("/") != "/homes/for_rent":
        raise ValueError("Source URL must use the Zillow Rent search route")

    if "searchQueryState=" not in parsed.query:
        raise ValueError("Source URL is missing searchQueryState")


def parse_zillow_url(url: str) -> dict[str, Any]:
    """Extract the decoded searchQueryState from a Zillow URL."""
    validate_rent_url(url)

    state = extract_search_query_state(url)
    if not isinstance(state, Mapping):
        raise ValueError("Extracted searchQueryState must be an object")

    return dict(state)


def extract_bathroom_state(
    search_query_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Preserve whether filterState.baths is absent or present."""
    filter_state = search_query_state.get("filterState", {})

    if not isinstance(filter_state, Mapping):
        raise ValueError("searchQueryState.filterState must be an object")

    present = "baths" in filter_state

    return {
        "baths_present": present,
        "baths": deepcopy(filter_state["baths"]) if present else None,
    }


def compare_bathroom_state(
    actual_state: Mapping[str, Any],
    expected_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Compare bathroom key presence, minimum value, and numeric type."""
    expected_present = expected_state.get("present")

    if not isinstance(expected_present, bool):
        raise ValueError("Expected bathrooms state must define boolean 'present'")

    actual_present = actual_state["baths_present"]
    actual_baths = actual_state["baths"]

    checks = {
        "presence_matches": actual_present == expected_present,
        "minimum_presence_matches": True,
        "minimum_value_matches": True,
        "minimum_type_matches": True,
        "no_unexpected_bathroom_fields": True,
    }

    actual_min = None
    actual_min_type = None

    if expected_present:
        expected_min = expected_state["min"]

        if not isinstance(actual_baths, Mapping):
            checks["minimum_presence_matches"] = False
            checks["minimum_value_matches"] = False
            checks["minimum_type_matches"] = False
            checks["no_unexpected_bathroom_fields"] = False
        else:
            actual_min_present = "min" in actual_baths
            checks["minimum_presence_matches"] = actual_min_present

            if actual_min_present:
                actual_min = actual_baths["min"]
                actual_min_type = type(actual_min).__name__

                # bool is deliberately excluded, despite being an int subclass.
                actual_is_numeric = type(actual_min) in (int, float)
                expected_is_numeric = type(expected_min) in (int, float)

                checks["minimum_value_matches"] = (
                    actual_is_numeric
                    and expected_is_numeric
                    and actual_min == expected_min
                )
                checks["minimum_type_matches"] = (
                    actual_is_numeric
                    and type(actual_min) is type(expected_min)
                )

            checks["no_unexpected_bathroom_fields"] = (
                set(actual_baths.keys()) == {"min"}
            )
    else:
        checks["minimum_presence_matches"] = (
            not isinstance(actual_baths, Mapping)
            or "min" not in actual_baths
        )
        checks["minimum_value_matches"] = not actual_present
        checks["minimum_type_matches"] = not actual_present
        checks["no_unexpected_bathroom_fields"] = not actual_present

    return {
        "actual": {
            "present": actual_present,
            "value": deepcopy(actual_baths),
        },
        "expected": deepcopy(dict(expected_state)),
        "actual_min": actual_min,
        "actual_min_type": actual_min_type,
        "checks": checks,
        "passed": all(checks.values()),
    }


def _write_json(path: Path, data: dict[str, Any], overwrite: bool = False) -> Path:
    """Write JSON atomically and protect existing evidence by default."""
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and not overwrite:
        existing = _read_json(path)
        if existing == data:
            return path
        raise FileExistsError(
            f"Refusing to overwrite existing evidence: {path}"
        )

    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(path)

    return path


def save_actual_output(
    scenario: dict[str, Any],
    actual_output: dict[str, Any],
    test_type: str = "fixture",
    overwrite: bool = False,
) -> Path:
    """Save actual test output under fixture/ or live/."""
    if test_type not in ("fixture", "live"):
        raise ValueError("test_type must be 'fixture' or 'live'")

    output_path = (
        scenario["scenario_dir"]
        / test_type
        / "actual_output.json"
    )

    return _write_json(output_path, actual_output, overwrite=overwrite)


@pytest.fixture
def f03_scenario_dirs():
    """Expose the six F03 scenario directories to tests."""
    return {
        name: F03_ROOT / name
        for name in SCENARIO_NAMES
    }
