"""Shared pytest fixtures for Rent Popular Amenities scenarios."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

EVIDENCE_ROOT = Path(__file__).resolve().parent
EXPECTED_FILENAME = "expected_output.json"
ACTUAL_RELATIVE_PATH = Path("fixture") / "actual_output.json"


def _scenario_directories() -> list[Path]:
    return sorted(
        path.parent
        for path in EVIDENCE_ROOT.glob("*/expected_output.json")
        if path.is_file()
    )


def _load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8-sig") as file:
            return json.load(file)
    except json.JSONDecodeError as exc:
        raise pytest.UsageError(
            f"Invalid JSON in {path}: line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc
    except OSError as exc:
        raise pytest.UsageError(f"Could not read {path}: {exc}") from exc


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    if "scenario_dir" not in metafunc.fixturenames:
        return

    scenarios = _scenario_directories()
    if not scenarios:
        raise pytest.UsageError(
            f"No {EXPECTED_FILENAME} files found in {EVIDENCE_ROOT}"
        )

    metafunc.parametrize(
        "scenario_dir",
        scenarios,
        ids=[path.name for path in scenarios],
    )


@pytest.fixture
def expected_output(scenario_dir: Path) -> dict[str, Any]:
    path = scenario_dir / EXPECTED_FILENAME
    data = _load_json(path)

    if not isinstance(data, dict):
        pytest.fail(f"{path} must contain a JSON object.", pytrace=False)

    return data


@pytest.fixture
def actual_output(scenario_dir: Path) -> dict[str, Any] | None:
    path = scenario_dir / ACTUAL_RELATIVE_PATH

    if not path.is_file():
        return None

    data = _load_json(path)

    if not isinstance(data, dict):
        pytest.fail(f"{path} must contain a JSON object.", pytrace=False)

    return data
