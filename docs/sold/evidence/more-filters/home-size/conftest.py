from __future__ import annotations

import sys
from pathlib import Path

import pytest


EVIDENCE_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = Path(__file__).resolve().parents[5]

if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from generate_outputs import (  # noqa: E402
    EXPECTED_ROUTE,
    build_expected_manifest,
    extract_actual_output,
    read_source_url,
    validate_source_url,
)


@pytest.fixture(scope="session")
def evidence_dir() -> Path:
    return EVIDENCE_DIR


@pytest.fixture(scope="session")
def repository_root() -> Path:
    return REPOSITORY_ROOT


@pytest.fixture(scope="session")
def expected_manifest() -> dict[str, dict]:
    return build_expected_manifest()


@pytest.fixture(scope="session")
def scenario_names(expected_manifest) -> list[str]:
    return sorted(expected_manifest)


@pytest.fixture
def scenario_paths(evidence_dir):
    def resolve(scenario: str) -> dict[str, Path]:
        directory = evidence_dir / Path(scenario)

        return {
            "directory": directory,
            "source": directory / "source_url.txt",
            "expected": directory / "expected_output.json",
            "actual": directory / "fixture" / "actual_output.json",
        }

    return resolve


@pytest.fixture
def load_source_url():
    return read_source_url


@pytest.fixture
def validate_url():
    return validate_source_url


@pytest.fixture
def extract_output():
    return extract_actual_output


@pytest.fixture(scope="session")
def expected_route() -> str:
    return EXPECTED_ROUTE
