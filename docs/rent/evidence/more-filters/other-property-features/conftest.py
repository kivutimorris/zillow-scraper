import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
SCENARIOS = sorted(path.parent for path in ROOT.rglob("source_url.txt"))

@pytest.fixture(params=SCENARIOS, ids=lambda path: path.name)
def scenario_dir(request) -> Path:
    return request.param

@pytest.fixture
def expected_output(scenario_dir: Path) -> dict:
    path = scenario_dir / "expected_output.json"
    assert path.is_file(), f"Missing expected output: {path}"
    return json.loads(path.read_text(encoding="utf-8-sig"))

@pytest.fixture
def actual_output(scenario_dir: Path) -> dict:
    path = scenario_dir / "fixture" / "actual_output.json"
    assert path.is_file(), f"Missing actual output: {path}"
    return json.loads(path.read_text(encoding="utf-8-sig"))
