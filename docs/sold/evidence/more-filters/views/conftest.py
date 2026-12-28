from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_ROOT = Path(__file__).resolve().parent

EXPECTED_ROUTE = "/homes/recently_sold/"

VIEW_KEYS = {"cityv", "mouv", "parkv", "watv"}

SCENARIOS = {
    "city": {
        "cityv": {"value": True},
    },
    "mountain": {
        "mouv": {"value": True},
    },
    "park": {
        "parkv": {"value": True},
    },
    "water": {
        "watv": {"value": True},
    },
    "combination/city-and-mountain": {
        "cityv": {"value": True},
        "mouv": {"value": True},
    },
    "combination/city-and-park": {
        "cityv": {"value": True},
        "parkv": {"value": True},
    },
    "combination/city-and-water": {
        "cityv": {"value": True},
        "watv": {"value": True},
    },
    "combination/mountain-and-park": {
        "mouv": {"value": True},
        "parkv": {"value": True},
    },
    "combination/mountain-and-water": {
        "mouv": {"value": True},
        "watv": {"value": True},
    },
    "combination/park-and-water": {
        "parkv": {"value": True},
        "watv": {"value": True},
    },
    "combination/city-and-mountain-and-park": {
        "cityv": {"value": True},
        "mouv": {"value": True},
        "parkv": {"value": True},
    },
    "combination/city-and-mountain-and-water": {
        "cityv": {"value": True},
        "mouv": {"value": True},
        "watv": {"value": True},
    },
    "combination/city-and-park-and-water": {
        "cityv": {"value": True},
        "parkv": {"value": True},
        "watv": {"value": True},
    },
    "combination/mountain-and-park-and-water": {
        "mouv": {"value": True},
        "parkv": {"value": True},
        "watv": {"value": True},
    },
    "combination/all-four": {
        "cityv": {"value": True},
        "mouv": {"value": True},
        "parkv": {"value": True},
        "watv": {"value": True},
    },
}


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
def expected_views(scenario_name):
    return SCENARIOS[scenario_name]
