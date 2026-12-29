import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

SCENARIOS = (
    "active",
    "coming-soon",
    "accepting-backup-offers",
    "pending-and-under-contract",
    "zillow-preview",
)

EXPECTED_ROUTE = "/homes/for_sale/"

EXPECTED_FILTER_STATES = {
    "active": {
        "lszp": {"value": False},
        "lscmsn": {"value": False},
    },
    "coming-soon": {
        "lszp": {"value": False},
        "lsact": {"value": False},
    },
    "accepting-backup-offers": {
        "lszp": {"value": False},
        "lscmsn": {"value": False},
        "lsact": {"value": False},
        "abo": {"value": True},
    },
    "pending-and-under-contract": {
        "lszp": {"value": False},
        "lscmsn": {"value": False},
        "lsact": {"value": False},
        "pnd": {"value": True},
    },
    "zillow-preview": {
        "lscmsn": {"value": False},
        "lsact": {"value": False},
    },
}


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing file: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def source_url(group: str) -> str:
    path = Path(group) / "source_url.txt"
    assert path.is_file(), f"Missing source URL: {path}"
    return path.read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("group", SCENARIOS)
def test_source_url_is_valid_zillow_sale_url(group):
    url = source_url(group)
    parsed = urlsplit(url)

    assert parsed.scheme == "https"
    assert parsed.hostname is not None
    assert (
        parsed.hostname == "zillow.com"
        or parsed.hostname.endswith(".zillow.com")
    )
    assert parsed.path == EXPECTED_ROUTE


@pytest.mark.parametrize("group", SCENARIOS)
def test_expected_output_exists_and_has_correct_route(group):
    output = read_json(Path(group) / "expected_output.json")

    assert output["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("group", SCENARIOS)
def test_actual_output_exists_and_has_correct_route(group):
    output = read_json(
        Path(group) / "fixture" / "actual_output.json"
    )

    assert output["route"] == EXPECTED_ROUTE


@pytest.mark.parametrize("group", SCENARIOS)
def test_expected_filter_state_matches_observations(group):
    output = read_json(Path(group) / "expected_output.json")

    assert output["filter_state"] == EXPECTED_FILTER_STATES[group]


@pytest.mark.parametrize("group", SCENARIOS)
def test_actual_filter_state_matches_expected(group):
    expected = read_json(Path(group) / "expected_output.json")
    actual = read_json(
        Path(group) / "fixture" / "actual_output.json"
    )

    assert actual["filter_state"] == expected["filter_state"]


@pytest.mark.parametrize("group", SCENARIOS)
def test_actual_output_matches_complete_expected_output(group):
    expected = read_json(Path(group) / "expected_output.json")
    actual = read_json(
        Path(group) / "fixture" / "actual_output.json"
    )

    assert actual == expected


@pytest.mark.parametrize("group", SCENARIOS)
def test_filter_state_values_are_boolean(group):
    expected = read_json(Path(group) / "expected_output.json")
    filter_state = expected["filter_state"]

    for key, entry in filter_state.items():
        assert isinstance(entry, dict), f"{group}: {key} must be an object"
        assert set(entry) == {"value"}, (
            f"{group}: {key} must contain only the value field"
        )
        assert type(entry["value"]) is bool, (
            f"{group}: {key}.value must be a Boolean"
        )


@pytest.mark.parametrize("group", SCENARIOS)
def test_actual_filter_state_values_are_boolean(group):
    actual = read_json(
        Path(group) / "fixture" / "actual_output.json"
    )

    for key, entry in actual["filter_state"].items():
        assert isinstance(entry, dict), f"{group}: {key} must be an object"
        assert set(entry) == {"value"}
        assert type(entry["value"]) is bool