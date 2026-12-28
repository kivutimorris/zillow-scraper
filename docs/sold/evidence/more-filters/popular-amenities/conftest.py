from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_ROOT = Path(__file__).resolve().parent

EXPECTED_ROUTE = "/homes/recently_sold/"
EVIDENCE_ID = "G9-SOLD-MORE-FILTERS-POPULAR-AMENITIES-1.0"

SCENARIOS = {
    "ac": {
        "ac": {"value": True},
    },
    "pool": {
        "pool": {"value": True},
    },
    "waterfront": {
        "wat": {"value": True},
    },
    "combinations/ac-and-pool": {
        "ac": {"value": True},
        "pool": {"value": True},
    },
    "combinations/ac-and-waterfront": {
        "ac": {"value": True},
        "wat": {"value": True},
    },
    "combinations/pool-and-waterfront": {
        "pool": {"value": True},
        "wat": {"value": True},
    },
    "combinations/all-three": {
        "ac": {"value": True},
        "wat": {"value": True},
        "pool": {"value": True},
    },
}

POPULAR_AMENITIES_KEYS = {"ac", "pool", "wat"}


@pytest.fixture(scope="session")
def scenario_names():
    return set(SCENARIOS)


@pytest.fixture(scope="session")
def scenario_directories():
    return {
        path.relative_to(EVIDENCE_ROOT).as_posix()
        for path in EVIDENCE_ROOT.rglob("*")
        if path.is_dir()
        and path.name not in {"__pycache__", ".pytest_cache"}
        and (path / "source_url.txt").is_file()
    }


@pytest.fixture(params=sorted(SCENARIOS))
def scenario_name(request):
    return request.param


@pytest.fixture
def scenario_dir(scenario_name):
    return EVIDENCE_ROOT / scenario_name


@pytest.fixture
def expected_amenities(scenario_name):
    return SCENARIOS[scenario_name]
