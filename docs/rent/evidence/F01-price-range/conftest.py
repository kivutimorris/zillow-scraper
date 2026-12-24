"""Shared helpers for F01 Rent Price Range evidence tests.

Fixture tests use supplied Zillow URLs and run offline.
Live tests may reuse these helpers after Playwright is installed.
"""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping

import pytest

from filter.functions.url_state_adapter import extract_search_query_state


F01_ROOT = Path(__file__).resolve().parent
SCENARIO_NAMES = (
    "no-min-max",
    "min-only",
    "max-only",
    "min-and-max",
    "clear",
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
    """Load and validate one F01 scenario's input and expected output."""
    directory = Path(scenario_dir)

    if not directory.is_absolute():
        directory = F01_ROOT / directory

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

    if not isinstance(input_data.get("expected_filter_state"), dict):
        raise ValueError(
            f"expected_filter_state must be an object in {directory}"
        )

    if not isinstance(input_data.get("expected_outer_state"), dict):
        raise ValueError(
            f"expected_outer_state must be an object in {directory}"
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
    """Load the user-supplied Zillow URL referenced by input.json."""
    directory = Path(scenario_dir)

    if not directory.is_absolute():
        directory = F01_ROOT / directory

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


def parse_zillow_url(url: str) -> dict[str, Any]:
    """Decode searchQueryState using the repository's shared URL adapter."""
    return extract_search_query_state(url)


def extract_price_state(
    search_query_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Extract filterState.mp while preserving key-presence information."""
    if not isinstance(search_query_state, Mapping):
        raise TypeError("search_query_state must be a mapping")

    filter_state = search_query_state.get("filterState", {})

    if not isinstance(filter_state, Mapping):
        raise ValueError("searchQueryState.filterState must be an object")

    mp_present = "mp" in filter_state
    mp_value = deepcopy(filter_state["mp"]) if mp_present else None

    return {
        "mp_present": mp_present,
        "mp": mp_value,
    }


def _compare_bound(
    actual_mp: Any,
    bound_name: str,
    expected_value: Any,
) -> bool:
    """Compare one mp bound, including explicit absence expectations."""
    if isinstance(expected_value, Mapping):
        if expected_value.get("present") is not False:
            raise ValueError(
                f"Unsupported expected {bound_name} representation: "
                f"{expected_value!r}"
            )
        return (
            isinstance(actual_mp, Mapping)
            and bound_name not in actual_mp
        )

    return (
        isinstance(actual_mp, Mapping)
        and bound_name in actual_mp
        and actual_mp[bound_name] == expected_value
    )


def compare_price_state(
    search_query_state: Mapping[str, Any],
    expected_filter_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Compare actual mp state against the scenario's expected mp state."""
    if not isinstance(expected_filter_state, Mapping):
        raise TypeError("expected_filter_state must be a mapping")

    expected_mp = expected_filter_state.get("mp")
    if not isinstance(expected_mp, Mapping):
        raise ValueError("expected_filter_state.mp must be an object")

    actual = extract_price_state(search_query_state)
    expected_mp_present = expected_mp.get("present")

    if not isinstance(expected_mp_present, bool):
        raise ValueError("expected_filter_state.mp.present must be boolean")

    mp_present_matches = actual["mp_present"] == expected_mp_present

    actual_mp = actual["mp"]

    if expected_mp_present:
        if not isinstance(actual_mp, Mapping):
            min_matches = False
            max_matches = False
        else:
            min_matches = (
                _compare_bound(actual_mp, "min", expected_mp["min"])
                if "min" in expected_mp
                else "min" not in actual_mp
            )
            max_matches = (
                _compare_bound(actual_mp, "max", expected_mp["max"])
                if "max" in expected_mp
                else "max" not in actual_mp
            )
    else:
        min_matches = not actual["mp_present"]
        max_matches = not actual["mp_present"]

    checks = {
        "mp_present": mp_present_matches,
        "min_matches": min_matches,
        "max_matches": max_matches,
    }

    return {
        "actual": actual,
        "expected": deepcopy(dict(expected_mp)),
        "checks": checks,
        "passed": all(checks.values()),
    }


def compare_outer_state(
    search_query_state: Mapping[str, Any],
    expected_outer_state: Mapping[str, Any],
) -> dict[str, Any]:
    """Compare outer searchQueryState fields independently of filterState."""
    if not isinstance(search_query_state, Mapping):
        raise TypeError("search_query_state must be a mapping")
    if not isinstance(expected_outer_state, Mapping):
        raise TypeError("expected_outer_state must be a mapping")

    checks: dict[str, bool] = {}

    for key, expected_value in expected_outer_state.items():
        checks[f"{key}_matches"] = (
            key in search_query_state
            and search_query_state[key] == expected_value
        )

    return {
        "actual": {
            key: deepcopy(search_query_state[key])
            for key in expected_outer_state
            if key in search_query_state
        },
        "expected": deepcopy(dict(expected_outer_state)),
        "checks": checks,
        "passed": all(checks.values()),
    }


def _write_json(
    path: Path,
    data: Mapping[str, Any],
    *,
    overwrite: bool = False,
) -> Path:
    """Write evidence JSON without silently replacing existing evidence."""
    if path.exists() and not overwrite:
        raise FileExistsError(
            f"Refusing to overwrite existing evidence file: {path}. "
            "Pass overwrite=True only after reviewing the existing file."
        )

    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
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
        directory = F01_ROOT / directory

    return _write_json(
        directory / test_type / "actual_output.json",
        actual_output,
        overwrite=overwrite,
    )


def save_test_result(
    scenario_dir: str | Path,
    test_result: Mapping[str, Any],
    *,
    test_type: str = "fixture",
    overwrite: bool = False,
) -> Path:
    """Save test_result.json under the scenario's fixture or live folder."""
    if test_type not in {"fixture", "live"}:
        raise ValueError("test_type must be 'fixture' or 'live'")

    directory = Path(scenario_dir)
    if not directory.is_absolute():
        directory = F01_ROOT / directory

    return _write_json(
        directory / test_type / "test_result.json",
        test_result,
        overwrite=overwrite,
    )


@pytest.fixture
def f01_scenario_dirs() -> list[Path]:
    """Return the five F01 scenario directories in a stable order."""
    return [F01_ROOT / name for name in SCENARIO_NAMES]
