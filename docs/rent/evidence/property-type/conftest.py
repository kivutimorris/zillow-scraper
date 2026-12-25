"""Shared pytest fixtures for Rent Property Type combination scenarios.

Expected layout:
    property-type/
        conftest.py
        test_fixture.py
        combinations/
            single-home-type/<scenario>/
                input.json
                expected_output.json
                source_url.txt
                fixture/actual_output.json
            multiple-home-types/<scenario>/
                ...
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest


EVIDENCE_ROOT = Path(__file__).resolve().parent
COMBINATIONS_ROOT = EVIDENCE_ROOT / "combinations"
HOME_TYPE_ROOT = EVIDENCE_ROOT / "home-type"
SPACE_ROOT = EVIDENCE_ROOT / "space"
SCENARIO_ROOTS = (COMBINATIONS_ROOT, HOME_TYPE_ROOT, SPACE_ROOT)

EXPECTED_FILENAME = "expected_output.json"
ACTUAL_RELATIVE_PATH = Path("fixture") / "actual_output.json"


def _scenario_directories() -> list[Path]:
    """Return every scenario directory containing an expected output."""
    scenarios: list[Path] = []

    for root in SCENARIO_ROOTS:
        if not root.is_dir():
            continue

        scenarios.extend(
            path.parent
            for path in root.rglob(EXPECTED_FILENAME)
            if path.is_file()
        )

    return sorted(set(scenarios))

def _scenario_id(scenario_dir: Path) -> str:
    """Create readable, unique pytest IDs relative to property-type/."""
    return scenario_dir.relative_to(EVIDENCE_ROOT).as_posix()


def _load_json(path: Path) -> Any:
    """Load JSON and provide a useful error for malformed fixture files."""
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as exc:
        raise pytest.UsageError(
            f"Invalid JSON in {path}: line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc
    except OSError as exc:
        raise pytest.UsageError(f"Could not read {path}: {exc}") from exc


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    """Parametrize tests over all discovered expected-output scenarios."""
    if "scenario_dir" not in metafunc.fixturenames:
        return

    scenarios = _scenario_directories()
    if not scenarios:
        raise pytest.UsageError(
            f"No {EXPECTED_FILENAME} files found under any scenario root: "
            f"{', '.join(str(root) for root in SCENARIO_ROOTS)}"
        )

    metafunc.parametrize(
        "scenario_dir",
        scenarios,
        ids=[_scenario_id(path) for path in scenarios],
    )


@pytest.fixture
def expected_output(scenario_dir: Path) -> dict[str, Any]:
    """Expected route and filter state for one scenario."""
    path = scenario_dir / EXPECTED_FILENAME
    data = _load_json(path)
    if not isinstance(data, dict):
        pytest.fail(f"{path} must contain a JSON object.", pytrace=False)
    return data


@pytest.fixture
def actual_output(scenario_dir: Path) -> dict[str, Any] | None:
    """Load offline URL-parser output from the scenario's fixture directory."""
    path = scenario_dir / ACTUAL_RELATIVE_PATH
    if not path.is_file():
        return None

    data = _load_json(path)
    if not isinstance(data, dict):
        pytest.fail(f"{path} must contain a JSON object.", pytrace=False)
    return data