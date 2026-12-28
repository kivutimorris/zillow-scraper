import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_ROOT = Path(__file__).resolve().parent

EXPECTED_ROUTE = "/homes/recently_sold/"
EVIDENCE_ID = "G9-SOLD-MORE-FILTERS-SENIOR-HOUSING-1.0"

# Independent Senior Housing scenario manifest.
# Only the 55plus filter state is included.
SCENARIOS = {
    "include": {},
    "dont-show": {
        "55plus": {
            "value": "e",
        },
    },
    "only-show": {
        "55plus": {
            "value": "o",
        },
    },
}

SENIOR_HOUSING_KEYS = {"55plus"}

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture(scope="session")
def scenario_names():
    return set(SCENARIOS)


@pytest.fixture(scope="session")
def scenario_directories():
    return {
        path.name
        for path in EVIDENCE_ROOT.iterdir()
        if path.is_dir()
        and path.name not in {"__pycache__", ".pytest_cache"}
    }


@pytest.fixture(params=sorted(SCENARIOS))
def scenario_name(request):
    return request.param


@pytest.fixture
def scenario_dir(scenario_name):
    return EVIDENCE_ROOT / scenario_name


@pytest.fixture
def source_url(scenario_dir):
    path = scenario_dir / "source_url.txt"

    if not path.is_file():
        raise FileNotFoundError(
            f"Missing source URL: {path}"
        )

    return path.read_text(encoding="utf-8").strip()


@pytest.fixture
def source_route(source_url):
    return urlsplit(source_url).path


@pytest.fixture
def expected_state(scenario_name):
    return SCENARIOS[scenario_name]


@pytest.fixture
def expected_output(scenario_dir):
    path = scenario_dir / "expected_output.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def actual_output(scenario_dir):
    path = scenario_dir / "fixture" / "actual_output.json"
    return json.loads(path.read_text(encoding="utf-8"))
