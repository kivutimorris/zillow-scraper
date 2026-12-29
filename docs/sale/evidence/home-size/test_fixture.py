import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest


ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

VALUES = (
    500, 750, 1000, 1250, 1500,
    1750, 2000, 2250, 2500, 2750,
    3000, 3500, 4000, 5000, 7500,
)

SCENARIOS = {
    **{f"min-only/{value}": {"min": value} for value in VALUES},
    "min-only/no-min": None,
    **{f"max-only/{value}": {"max": value} for value in VALUES},
    "max-only/no-max": None,
    "min-and-max": {"max": 7500, "min": 500},
}


def read_source_url(name: str) -> str:
    path = ROOT / name / "source_url.txt"

    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    return path.read_text(encoding="utf-8").strip()


def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def source_state(name: str) -> dict:
    url = read_source_url(name)
    query = parse_qs(urlparse(url).query, keep_blank_values=True)
    values = query.get("searchQueryState", [])

    assert len(values) == 1

    state = json.loads(values[0])
    assert isinstance(state, dict)

    return state


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_url_exists(name):
    assert (ROOT / name / "source_url.txt").is_file()


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_url_is_zillow(name):
    parsed = urlparse(read_source_url(name))

    assert parsed.scheme == "https"
    assert parsed.netloc.lower() in {
        "www.zillow.com",
        "zillow.com",
    }


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_route(name):
    parsed = urlparse(read_source_url(name))

    assert parsed.path == EXPECTED_ROUTE


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_contains_one_search_state(name):
    query = parse_qs(urlparse(read_source_url(name)).query)

    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("name", SCENARIOS)
def test_source_has_valid_filter_state(name):
    state = source_state(name)

    assert isinstance(state, dict)
    assert isinstance(state.get("filterState"), dict)


@pytest.mark.parametrize("name", SCENARIOS)
def test_home_size_state(name):
    filter_state = source_state(name)["filterState"]
    expected_sqft = SCENARIOS[name]

    if expected_sqft is None:
        assert "sqft" not in filter_state
    else:
        assert filter_state.get("sqft") == expected_sqft


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_output_exists(name):
    path = ROOT / name / "expected_output.json"

    assert path.is_file()


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_route(name):
    output = read_json(ROOT / name / "expected_output.json")

    assert output["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("name", SCENARIOS)
def test_expected_state_matches_source(name):
    output = read_json(ROOT / name / "expected_output.json")

    assert output["search_query_state"] == source_state(name)


@pytest.mark.parametrize("name", SCENARIOS)
def test_actual_output_exists(name):
    path = ROOT / name / "fixture" / "actual_output.json"

    assert path.is_file()


@pytest.mark.parametrize("name", SCENARIOS)
def test_actual_output_matches_expected(name):
    expected = read_json(ROOT / name / "expected_output.json")
    actual = read_json(
        ROOT / name / "fixture" / "actual_output.json"
    )

    assert actual == expected