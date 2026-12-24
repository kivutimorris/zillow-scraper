import json
from urllib.parse import urlsplit, parse_qs

import pytest

from workflows.search.zillow_url_builder import (
    build_property_type_url,
    ALL_PROPERTY_TYPE_KEYS,
    PROPERTY_TYPE_KEYS,
)


BASE_URL = (
    "https://www.zillow.com/homes/for_sale/"
    "?searchQueryState="
    "%7B%22pagination%22%3A%7B%7D%2C"
    "%22isMapVisible%22%3Afalse%2C"
    "%22filterState%22%3A%7B"
    "%22sort%22%3A%7B%22value%22%3A%22globalrelevanceex%22%7D"
    "%7D%2C%22isListVisible%22%3Atrue%2C"
    "%22usersSearchTerm%22%3A%22%22%7D"
)


def get_filter_state(url):
    parameters = parse_qs(urlsplit(url).query)

    return json.loads(
        parameters["searchQueryState"][0]
    )["filterState"]


@pytest.mark.parametrize(
    "property_type",
    [
        "Houses",
        "Townhomes",
        "Multi-family",
        "Condos/Co-ops",
        "Lots/Land",
        "Apartments",
        "Manufactured",
    ],
)
def test_selected_property_type_omits_its_keys(property_type):
    result = build_property_type_url(
        BASE_URL,
        property_type,
    )

    filters = get_filter_state(result)

    selected_keys = PROPERTY_TYPE_KEYS[property_type]

    for key in selected_keys:
        assert key not in filters

    for key in ALL_PROPERTY_TYPE_KEYS - selected_keys:
        assert filters[key] == {"value": False}


def test_any_removes_all_property_type_restrictions():
    result = build_property_type_url(
        BASE_URL,
        "Any",
    )

    filters = get_filter_state(result)

    for key in ALL_PROPERTY_TYPE_KEYS:
        assert key not in filters


def test_condos_coops_omits_both_condo_keys():
    result = build_property_type_url(
        BASE_URL,
        "Condos/Co-ops",
    )

    filters = get_filter_state(result)

    assert "con" not in filters
    assert "apco" not in filters


def test_property_type_change_preserves_price_filter():
    state = {
        "pagination": {},
        "isMapVisible": False,
        "filterState": {
            "sort": {
                "value": "globalrelevanceex"
            },
            "price": {
                "min": 300000,
                "max": 500000,
            },
        },
        "isListVisible": True,
        "usersSearchTerm": "",
    }

    import urllib.parse

    url = (
        "https://www.zillow.com/homes/for_sale/"
        "?searchQueryState="
        + urllib.parse.quote(json.dumps(state))
    )

    result = build_property_type_url(
        url,
        "Manufactured",
    )

    filters = get_filter_state(result)

    assert filters["price"] == {
        "min": 300000,
        "max": 500000,
    }


def test_property_type_change_preserves_other_search_state():
    state = {
        "pagination": {},
        "isMapVisible": False,
        "mapBounds": {
            "west": -86.0,
            "east": -73.0,
        },
        "filterState": {
            "sort": {
                "value": "globalrelevanceex"
            },
            "price": {
                "min": 300000,
            },
        },
        "isListVisible": True,
        "usersSearchTerm": "Example",
    }

    import urllib.parse

    url = (
        "https://www.zillow.com/homes/for_sale/"
        "?searchQueryState="
        + urllib.parse.quote(json.dumps(state))
    )

    result = build_property_type_url(
        url,
        "Apartments",
    )

    parameters = parse_qs(urlsplit(result).query)

    updated_state = json.loads(
        parameters["searchQueryState"][0]
    )

    assert updated_state["mapBounds"] == state["mapBounds"]
    assert updated_state["usersSearchTerm"] == "Example"
    assert updated_state["isListVisible"] is True
    assert updated_state["filterState"]["price"] == {
        "min": 300000
    }


@pytest.mark.parametrize(
    "invalid",
    [
        "",
        "Unknown",
        "houses",
        None,
        123,
    ],
)
def test_invalid_property_type_is_rejected(invalid):
    with pytest.raises(ValueError):
        build_property_type_url(
            BASE_URL,
            invalid,
        )


def test_non_zillow_url_is_rejected():
    with pytest.raises(ValueError):
        build_property_type_url(
            "https://example.com/?searchQueryState=%7B%7D",
            "Houses",
        )
