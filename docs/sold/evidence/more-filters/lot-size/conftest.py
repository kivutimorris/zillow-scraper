from __future__ import annotations

import sys
from pathlib import Path

import pytest


# ---------------------------------------------------------------------
# Repository paths
# ---------------------------------------------------------------------

EVIDENCE_DIR = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[5]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


# Import the independent manifest and adapter helpers.
from generate_outputs import (
    EXPECTED_ROUTE,
    MANIFEST,
    extract_scoped_filter_state,
    load_source_url,
)


# ---------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------

@pytest.fixture(scope="session")
def evidence_dir() -> Path:
    return EVIDENCE_DIR


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture(scope="session")
def expected_route() -> str:
    return EXPECTED_ROUTE


@pytest.fixture(scope="session")
def manifest() -> dict:
    return MANIFEST


@pytest.fixture(scope="session")
def scenario_names() -> list[str]:
    return list(MANIFEST.keys())


@pytest.fixture
def scenario_dir(evidence_dir):
    def _scenario_dir(scenario_name: str) -> Path:
        path = evidence_dir / scenario_name

        if not path.is_dir():
            raise FileNotFoundError(
                f"Scenario directory does not exist: {path}"
            )

        return path

    return _scenario_dir


@pytest.fixture
def source_url(scenario_dir):
    def _source_url(scenario_name: str) -> str:
        return load_source_url(scenario_dir(scenario_name))

    return _source_url


@pytest.fixture
def expected_output(scenario_dir):
    def _expected_output(scenario_name: str) -> dict:
        path = scenario_dir(scenario_name) / "expected_output.json"

        if not path.is_file():
            raise FileNotFoundError(
                f"Missing expected output: {path}"
            )

        import json

        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    return _expected_output


@pytest.fixture
def actual_output(scenario_dir):
    def _actual_output(scenario_name: str) -> dict:
        path = (
            scenario_dir(scenario_name)
            / "fixture"
            / "actual_output.json"
        )

        if not path.is_file():
            raise FileNotFoundError(
                f"Missing adapter output: {path}"
            )

        import json

        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    return _actual_output


@pytest.fixture
def adapter_filter_state():
    return extract_scoped_filter_state