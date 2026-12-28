from urllib.parse import urlsplit

from conftest import (
    EVIDENCE_ID,
    EXPECTED_ROUTE,
    SCENARIOS,
    SENIOR_HOUSING_KEYS,
)


def test_scenario_directories_match_manifest(
    scenario_directories,
    scenario_names,
):
    assert scenario_directories == scenario_names


def test_source_url_is_https_zillow(source_url):
    parsed = urlsplit(source_url)

    assert parsed.scheme == "https"
    assert parsed.netloc.lower() in {
        "www.zillow.com",
        "zillow.com",
    }


def test_source_url_has_expected_route(source_route):
    assert source_route == EXPECTED_ROUTE


def test_source_url_has_exactly_one_search_query_state(
    source_url,
):
    parsed = urlsplit(source_url)

    assert parsed.query.count("searchQueryState=") == 1


def test_expected_output_exists(scenario_dir):
    path = scenario_dir / "expected_output.json"

    assert path.is_file(), (
        f"Missing expected output: {path}"
    )


def test_actual_output_exists(scenario_dir):
    path = scenario_dir / "fixture" / "actual_output.json"

    assert path.is_file(), (
        f"Missing actual output: {path}"
    )


def test_expected_output_is_dictionary(expected_output):
    assert isinstance(expected_output, dict)


def test_actual_output_is_dictionary(actual_output):
    assert isinstance(actual_output, dict)


def test_expected_evidence_id(expected_output):
    assert expected_output["evidence_id"] == EVIDENCE_ID


def test_actual_evidence_id(actual_output):
    assert actual_output["evidence_id"] == EVIDENCE_ID


def test_expected_scenario_name(
    expected_output,
    scenario_name,
):
    assert expected_output["scenario"] == scenario_name


def test_actual_scenario_name(
    actual_output,
    scenario_name,
):
    assert actual_output["scenario"] == scenario_name


def test_expected_route(expected_output):
    assert expected_output["route"] == EXPECTED_ROUTE


def test_actual_route(actual_output):
    assert actual_output["route"] == EXPECTED_ROUTE


def test_expected_senior_housing_state(
    expected_output,
    expected_state,
):
    assert expected_output["senior_housing"] == expected_state


def test_actual_senior_housing_state(
    actual_output,
    expected_state,
):
    assert actual_output["senior_housing"] == expected_state


def test_expected_senior_housing_keys(expected_output):
    assert set(
        expected_output["senior_housing"]
    ).issubset(SENIOR_HOUSING_KEYS)


def test_actual_senior_housing_keys(actual_output):
    assert set(
        actual_output["senior_housing"]
    ).issubset(SENIOR_HOUSING_KEYS)


def test_actual_matches_expected(
    actual_output,
    expected_output,
):
    assert actual_output == expected_output


def test_include_senior_housing_key_is_omitted(
    scenario_name,
    actual_output,
):
    if scenario_name == "include":
        assert "55plus" not in actual_output["senior_housing"]


def test_dont_show_value_is_string_e(
    scenario_name,
    actual_output,
):
    if scenario_name == "dont-show":
        value = actual_output["senior_housing"]["55plus"]["value"]

        assert type(value) is str
        assert value == "e"


def test_only_show_value_is_string_o(
    scenario_name,
    actual_output,
):
    if scenario_name == "only-show":
        value = actual_output["senior_housing"]["55plus"]["value"]

        assert type(value) is str
        assert value == "o"


def test_manifest_contains_exactly_three_scenarios():
    assert set(SCENARIOS) == {
        "include",
        "dont-show",
        "only-show",
    }


def test_manifest_uses_string_values():
    assert SCENARIOS["dont-show"]["55plus"]["value"] == "e"
    assert type(
        SCENARIOS["dont-show"]["55plus"]["value"]
    ) is str

    assert SCENARIOS["only-show"]["55plus"]["value"] == "o"
    assert type(
        SCENARIOS["only-show"]["55plus"]["value"]
    ) is str
