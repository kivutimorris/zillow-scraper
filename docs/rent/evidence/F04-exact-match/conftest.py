import json
import sys
from copy import deepcopy
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

EVIDENCE_ROOT = Path(__file__).resolve().parent


def discover_scenarios():
    """Find scenario directories containing input.json."""
    return sorted(
        path.parent
        for path in EVIDENCE_ROOT.rglob("input.json")
    )


def load_json(path):
    """Load a UTF-8 JSON fixture."""
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_scenario(scenario_dir):
    """Load all source and fixture data for one scenario."""
    input_path = scenario_dir / "input.json"
    expected_path = scenario_dir / "expected_output.json"
    source_path = scenario_dir / "source_url.txt"

    missing = [
        path.name
        for path in (input_path, expected_path, source_path)
        if not path.is_file()
    ]

    if missing:
        raise AssertionError(
            f"Missing files in {scenario_dir}: {', '.join(missing)}"
        )

    input_data = load_json(input_path)
    expected_data = load_json(expected_path)

    # Remove only the line ending, preserving the URL itself.
    source_url = source_path.read_bytes().decode("utf-8").rstrip("\r\n")

    return {
        "directory": scenario_dir,
        "scenario": scenario_dir.relative_to(EVIDENCE_ROOT).as_posix(),
        "input": input_data,
        "expected": expected_data,
        "source_url": source_url,
    }


def parse_zillow_search_state(source_url):
    """Extract and decode Zillow's searchQueryState parameter."""
    parsed_url = urlparse(source_url)
    query_parameters = parse_qs(
        parsed_url.query,
        keep_blank_values=True,
    )

    values = query_parameters.get("searchQueryState")

    if not values or len(values) != 1:
        raise AssertionError(
            "Source URL must contain exactly one searchQueryState parameter."
        )

    try:
        return json.loads(values[0])
    except json.JSONDecodeError as exc:
        raise AssertionError(
            f"Invalid searchQueryState JSON: {exc}"
        ) from exc


def pytest_generate_tests(metafunc):
    """Parametrize tests with every discovered F04 scenario."""
    if "scenario_case" not in metafunc.fixturenames:
        return

    scenario_dirs = discover_scenarios()

    parameters = [
        pytest.param(
            directory,
            id=directory.relative_to(EVIDENCE_ROOT).as_posix(),
        )
        for directory in scenario_dirs
    ]

    metafunc.parametrize(
        "scenario_case",
        parameters,
        indirect=True,
    )


@pytest.fixture
def scenario_case(request):
    """Provide loaded data for one F04 scenario."""
    return load_scenario(request.param)


def capture_actual_output(scenario_case):
    """
    Capture the actual output returned by the repository URL-state adapter.

    This is offline adapter execution using the original supplied URL.
    It does not represent live Zillow browser interaction.
    """
    source_url = scenario_case["source_url"]

    search_query_state = extract_search_query_state(source_url)

    filter_state = search_query_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise AssertionError(
            f"{scenario_case['scenario']}: filterState must be an object"
        )

    beds_key_present = "beds" in filter_state

    actual_output = {
        "scenario": scenario_case["scenario"],
        "status": "ACTUAL",
        "verification_type": "offline_url_state_adapter",
        "source": "filter.functions.url_state_adapter.extract_search_query_state",
        "route": "/homes/for_rent/",
        "beds_key_present": beds_key_present,
        "filter_state": {
            "beds": deepcopy(filter_state["beds"])
            if beds_key_present
            else None
        },
        "search_query_state": deepcopy(search_query_state),
    }

    return actual_output


def save_actual_output(scenario_case, actual_output, overwrite=False):
    """
    Save actual adapter output without silently replacing existing evidence.

    Existing identical evidence is accepted.
    Existing different evidence is protected unless overwrite=True.
    """
    output_path = (
        scenario_case["directory"]
        / "fixture"
        / "actual_output.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists() and not overwrite:
        existing = load_json(output_path)

        if existing == actual_output:
            return output_path

        raise FileExistsError(
            "Refusing to overwrite different actual evidence: "
            f"{output_path}"
        )

    temporary_path = output_path.with_suffix(".json.tmp")

    temporary_path.write_text(
        json.dumps(
            actual_output,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    temporary_path.replace(output_path)

    return output_path
