from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


def read_json(path: Path) -> dict:
    assert path.is_file(), f"Missing JSON file: {path}"

    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def test_manifest_has_33_scenarios(expected_manifest):
    assert len(expected_manifest) == 33


def test_expected_scenario_inventory(scenario_names):
    expected = (
        [f"max-only/{size}" for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )]
        + ["max-only/no-max"]
        + ["min-and-max"]
        + [f"min-only/{size}" for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )]
        + ["min-only/no-min"]
    )

    assert set(scenario_names) == set(expected)


@pytest.mark.parametrize(
    "scenario",
    [
        f"max-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ],
)
def test_max_only_expected_state(scenario, expected_manifest):
    size = int(scenario.split("/")[-1])

    assert expected_manifest[scenario] == {
        "filter_state": {"sqft": {"max": size}},
        "route": "/homes/recently_sold/",
    }


@pytest.mark.parametrize(
    "scenario",
    [
        f"min-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ],
)
def test_min_only_expected_state(scenario, expected_manifest):
    size = int(scenario.split("/")[-1])

    assert expected_manifest[scenario] == {
        "filter_state": {"sqft": {"min": size}},
        "route": "/homes/recently_sold/",
    }


def test_no_max_expected_state(expected_manifest):
    assert expected_manifest["max-only/no-max"] == {
        "filter_state": {},
        "route": "/homes/recently_sold/",
    }


def test_no_min_expected_state(expected_manifest):
    assert expected_manifest["min-only/no-min"] == {
        "filter_state": {},
        "route": "/homes/recently_sold/",
    }


def test_min_and_max_expected_state(expected_manifest):
    assert expected_manifest["min-and-max"] == {
        "filter_state": {
            "sqft": {
                "min": 2250,
                "max": 7500,
            }
        },
        "route": "/homes/recently_sold/",
    }


@pytest.mark.parametrize(
    "scenario",
    [
        "max-only/no-max",
        "min-only/no-min",
    ],
)
def test_unbounded_scenarios_omit_sqft(scenario, expected_manifest):
    assert "sqft" not in expected_manifest[scenario]["filter_state"]


@pytest.mark.parametrize("scenario", [
    "min-and-max",
])
def test_combined_scenario_has_both_bounds(scenario, expected_manifest):
    sqft = expected_manifest[scenario]["filter_state"]["sqft"]

    assert sqft == {"min": 2250, "max": 7500}
    assert type(sqft["min"]) is int
    assert type(sqft["max"]) is int


@pytest.mark.parametrize(
    "scenario",
    [
        f"max-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        f"min-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        "max-only/no-max",
        "min-only/no-min",
        "min-and-max",
    ],
)
def test_source_url_exists_and_is_valid(
    scenario,
    scenario_paths,
    load_source_url,
    validate_url,
):
    paths = scenario_paths(scenario)

    assert paths["source"].is_file()

    url = load_source_url(paths["source"])
    validate_url(url, scenario)

    parsed = urlsplit(url)
    assert parsed.scheme == "https"
    assert parsed.hostname == "www.zillow.com"
    assert parsed.path == "/homes/recently_sold/"


@pytest.mark.parametrize(
    "scenario",
    [
        f"max-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        f"min-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        "max-only/no-max",
        "min-only/no-min",
        "min-and-max",
    ],
)
def test_source_url_contains_one_search_query_state(
    scenario,
    scenario_paths,
    load_source_url,
):
    url = load_source_url(scenario_paths(scenario)["source"])
    query = parse_qs(urlsplit(url).query, keep_blank_values=True)

    assert len(query.get("searchQueryState", [])) == 1


@pytest.mark.parametrize(
    "scenario",
    [
        f"max-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        f"min-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        "max-only/no-max",
        "min-only/no-min",
        "min-and-max",
    ],
)
def test_expected_output_exists_and_matches_manifest(
    scenario,
    scenario_paths,
    expected_manifest,
):
    expected_file = scenario_paths(scenario)["expected"]
    expected_output = read_json(expected_file)

    assert expected_output == expected_manifest[scenario]


@pytest.mark.parametrize(
    "scenario",
    [
        f"max-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        f"min-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        "max-only/no-max",
        "min-only/no-min",
        "min-and-max",
    ],
)
def test_actual_output_exists_and_matches_expected(
    scenario,
    scenario_paths,
    expected_manifest,
):
    paths = scenario_paths(scenario)

    expected_output = read_json(paths["expected"])
    actual_output = read_json(paths["actual"])

    assert expected_output == expected_manifest[scenario]
    assert actual_output == expected_output


@pytest.mark.parametrize(
    "scenario",
    [
        f"max-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        f"min-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        "max-only/no-max",
        "min-only/no-min",
        "min-and-max",
    ],
)
def test_adapter_output_matches_expected(
    scenario,
    scenario_paths,
    expected_manifest,
    load_source_url,
    validate_url,
    extract_output,
):
    paths = scenario_paths(scenario)
    url = load_source_url(paths["source"])

    validate_url(url, scenario)
    actual = extract_output(url, scenario)

    assert actual == expected_manifest[scenario]


@pytest.mark.parametrize(
    "scenario",
    [
        f"max-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + [
        f"min-only/{size}"
        for size in (
            500, 750, 1000, 1250, 1500,
            1750, 2000, 2250, 2500, 2750,
            3000, 3500, 4000, 5000, 7500,
        )
    ]
    + ["min-and-max"],
)
def test_sqft_bounds_are_integers(
    scenario,
    scenario_paths,
    load_source_url,
    extract_output,
):
    url = load_source_url(scenario_paths(scenario)["source"])
    actual = extract_output(url, scenario)
    sqft = actual["filter_state"]["sqft"]

    for value in sqft.values():
        assert type(value) is int


@pytest.mark.parametrize(
    "scenario",
    [
        "max-only/no-max",
        "min-only/no-min",
    ],
)
def test_unbounded_actual_output_omits_sqft(
    scenario,
    scenario_paths,
):
    actual = read_json(scenario_paths(scenario)["actual"])

    assert "sqft" not in actual["filter_state"]


def test_all_actual_outputs_use_sold_route(
    scenario_names,
    scenario_paths,
):
    for scenario in scenario_names:
        actual = read_json(scenario_paths(scenario)["actual"])

        assert actual["route"] == "/homes/recently_sold/"
