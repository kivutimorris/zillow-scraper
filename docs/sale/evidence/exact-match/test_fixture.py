import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EVIDENCE_ROOT = Path(__file__).resolve().parent

SCENARIOS = {
    "studio": 0,
    "1": 1,
    "2": 2,
    "3": 3,
    "4": 4,
    "5": 5,
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("scenario, bedrooms", SCENARIOS.items())
def test_expected_output(scenario, bedrooms):
    expected = read_json(
        EVIDENCE_ROOT / scenario / "expected_output.json"
    )

    assert expected == {
        "route": "/homes/for_sale/",
        "filterState": {
            "beds": {
                "min": bedrooms,
                "max": bedrooms,
            }
        },
    }


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_source_url_matches_expected(scenario):
    folder = EVIDENCE_ROOT / scenario
    url = (folder / "source_url.txt").read_text(encoding="utf-8").strip()

    parsed = urlsplit(url)
    state = extract_search_query_state(url)

    actual_source_state = {
        "route": parsed.path,
        "filterState": {
            "beds": state.get("filterState", {}).get("beds")
        },
    }

    expected = read_json(folder / "expected_output.json")

    assert parsed.netloc == "www.zillow.com"
    assert actual_source_state == expected


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_output_matches_expected(scenario):
    folder = EVIDENCE_ROOT / scenario

    expected = read_json(folder / "expected_output.json")
    actual = read_json(folder / "fixture" / "actual_output.json")

    assert actual == expected