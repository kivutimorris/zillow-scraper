from pathlib import Path

import pytest


# Folder structure:
# docs/sold/evidence/more-filters/year-built/conftest.py
PROJECT_ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_ROOT = Path(__file__).resolve().parent

EXPECTED_ROUTE = "/homes/recently_sold/"

# Independent evidence manifest.
# Do not derive these values from expected_output.json or actual_output.json.
SCENARIOS = {
    "max-only": {
        "built": {
            "max": 2025,
        },
    },
    "min-only": {
        "built": {
            "min": 2000,
        },
    },
    "min-and-max": {
        "built": {
            "max": 2025,
            "min": 2020,
        },
    },
}

EXPECTED_SCENARIO_NAMES = set(SCENARIOS)


@pytest.fixture(scope="session")
def project_root():
    return PROJECT_ROOT


@pytest.fixture(scope="session")
def evidence_root():
    return EVIDENCE_ROOT


@pytest.fixture(scope="session")
def scenario_manifest():
    return SCENARIOS


@pytest.fixture(scope="session")
def scenario_names():
    return EXPECTED_SCENARIO_NAMES


@pytest.fixture(scope="session")
def scenario_directories(evidence_root):
    return {
        path.name: path
        for path in evidence_root.iterdir()
        if path.is_dir()
    }


@pytest.fixture(scope="session")
def adapter():
    from filter.functions.url_state_adapter import (
        extract_search_query_state,
    )

    return extract_search_query_state
