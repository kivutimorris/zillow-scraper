import json
from urllib.parse import parse_qs, urlsplit

import pytest

from workflows.search.zillow_url_builder import (
    build_initial_price_url,
)


def get_search_state(url):
    query = parse_qs(urlsplit(url).query)
    return json.loads(query["searchQueryState"][0])


def test_creates_initial_for_sale_search_url():
    result = build_initial_price_url(
        "https://www.zillow.com/homes/",
        minimum=300000,
        maximum=500000,
    )

    parts = urlsplit(result)

    assert parts.path == "/homes/for_sale/"

    state = get_search_state(result)

    assert state["filterState"]["price"] == {
        "min": 300000,
        "max": 500000,
    }


def test_initial_state_does_not_invent_map_bounds():
    result = build_initial_price_url(
        "https://www.zillow.com/homes/",
        minimum=300000,
        maximum=500000,
    )

    state = get_search_state(result)

    assert "mapBounds" not in state
    assert state["isMapVisible"] is False
    assert state["isListVisible"] is True


def test_supports_minimum_only():
    result = build_initial_price_url(
        "https://www.zillow.com/homes/",
        minimum=300000,
    )

    state = get_search_state(result)

    assert state["filterState"]["price"] == {
        "min": 300000,
    }


def test_supports_maximum_only():
    result = build_initial_price_url(
        "https://www.zillow.com/homes/",
        maximum=500000,
    )

    state = get_search_state(result)

    assert state["filterState"]["price"] == {
        "max": 500000,
    }


def test_existing_search_state_is_preserved():
    original = (
        "https://www.zillow.com/homes/for_sale/"
        "?searchQueryState="
        "%7B%22pagination%22%3A%7B%7D%2C"
        "%22filterState%22%3A%7B%22sort%22%3A"
        "%7B%22value%22%3A%22globalrelevanceex%22"
        "%7D%7D%7D"
    )

    result = build_initial_price_url(
        original,
        minimum=300000,
        maximum=500000,
    )

    state = get_search_state(result)

    assert state["filterState"]["price"] == {
        "min": 300000,
        "max": 500000,
    }

    assert state["filterState"]["sort"]["value"] == (
        "globalrelevanceex"
    )


def test_rejects_non_zillow_url():
    with pytest.raises(ValueError):
        build_initial_price_url(
            "https://example.com/homes/",
            minimum=300000,
        )


def test_rejects_invalid_price_range():
    with pytest.raises(ValueError):
        build_initial_price_url(
            "https://www.zillow.com/homes/",
            minimum=500000,
            maximum=300000,
        )
