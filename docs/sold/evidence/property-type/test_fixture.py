import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from generate_outputs import (
    ALLOWED_HOSTS,
    EXPECTED_ROUTE,
    EXPECTED_SCENARIOS,
    PROPERTY_TYPE_KEYS,
    extract_actual_output,
)

ROOT = Path(__file__).resolve().parent


@pytest.mark.parametrize("scenario", EXPECTED_SCENARIOS)
def test_scenario_files_exist(scenario):
    scenario_dir = ROOT / scenario
    assert (scenario_dir / "source_url.txt").is_file()
    assert (scenario_dir / "expected_output.json").is_file()
    assert (scenario_dir / "fixture" / "actual_output.json").is_file()


@pytest.mark.parametrize("scenario", EXPECTED_SCENARIOS)
def test_source_url_is_valid_sold_url(scenario):
    source_path = ROOT / scenario / "source_url.txt"
    url = source_path.read_text(encoding="utf-8").strip()
    parsed = urlsplit(url)
    query = parse_qs(parsed.query, keep_blank_values=True)

    assert parsed.scheme == "https"
    assert parsed.hostname in ALLOWED_HOSTS
    assert parsed.path == EXPECTED_ROUTE
    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize("scenario", EXPECTED_SCENARIOS)
def test_expected_output_matches_manifest(scenario):
    path = ROOT / scenario / "expected_output.json"
    actual = json.loads(path.read_text(encoding="utf-8"))
    expected_filter_state = EXPECTED_SCENARIOS[scenario]
    expected = {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state,
    }
    assert actual == expected


@pytest.mark.parametrize("scenario", EXPECTED_SCENARIOS)
def test_actual_output_matches_expected(scenario):
    expected_path = ROOT / scenario / "expected_output.json"
    actual_path = ROOT / scenario / "fixture" / "actual_output.json"
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    actual = json.loads(actual_path.read_text(encoding="utf-8"))
    assert actual == expected


@pytest.mark.parametrize("scenario", EXPECTED_SCENARIOS)
def test_adapter_output_matches_expected(scenario):
    source_path = ROOT / scenario / "source_url.txt"
    url = source_path.read_text(encoding="utf-8").strip()
    expected_path = ROOT / scenario / "expected_output.json"
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    assert extract_actual_output(url) == expected


@pytest.mark.parametrize("scenario", EXPECTED_SCENARIOS)
def test_property_type_keys_are_exact(scenario):
    path = ROOT / scenario / "expected_output.json"
    output = json.loads(path.read_text(encoding="utf-8"))
    filter_state = output["filter_state"]

    assert set(filter_state).issubset(set(PROPERTY_TYPE_KEYS))
    for key, state in filter_state.items():
        assert state == {"value": False}
        assert type(state["value"]) is bool


def test_all_selected_omits_all_property_type_keys():
    output = json.loads(
        (ROOT / "all-selected" / "expected_output.json").read_text(encoding="utf-8")
    )
    assert output["filter_state"] == {}


def test_all_deselected_contains_all_property_type_keys():
    output = json.loads(
        (ROOT / "all-deselected" / "expected_output.json").read_text(encoding="utf-8")
    )
    assert set(output["filter_state"]) == set(PROPERTY_TYPE_KEYS)
    assert all(
        state == {"value": False} for state in output["filter_state"].values()
    )


@pytest.mark.parametrize(
    ("scenario", "omitted_keys"),
    [
        ("houses", {"sf"}),
        ("townhomes", {"tow"}),
        ("multi-family", {"mf"}),
        ("condos-co-ops", {"con", "apco"}),
        ("lots-land", {"land"}),
        ("apartments", {"apa", "apco"}),
        ("manufactured", {"manu"}),
    ],
)
def test_individual_property_type_selection(scenario, omitted_keys):
    output = json.loads(
        (ROOT / scenario / "expected_output.json").read_text(encoding="utf-8")
    )
    filter_state = output["filter_state"]

    assert set(filter_state) == set(PROPERTY_TYPE_KEYS) - omitted_keys
    assert all(
        state == {"value": False} for state in filter_state.values()
    )


def test_apco_is_omitted_for_both_apartments_and_condos():
    for scenario in ("apartments", "condos-co-ops"):
        output = json.loads(
            (ROOT / scenario / "expected_output.json").read_text(encoding="utf-8")
        )
        assert "apco" not in output["filter_state"]


def test_all_scenarios_use_sold_route():
    for scenario in EXPECTED_SCENARIOS:
        for filename in (
            "expected_output.json",
            "fixture/actual_output.json",
        ):
            output = json.loads(
                (ROOT / scenario / filename).read_text(encoding="utf-8")
            )
            assert output["route"] == EXPECTED_ROUTE
