import json
from urllib.parse import parse_qs, urlsplit

import pytest

from workflows.search.zillow_url_builder import build_price_url


@pytest.fixture
def original_url():
    state = {
        "pagination": {},
        "isMapVisible": True,
        "mapBounds": {
            "west": -86.07225494790669,
            "east": -73.43797760415669,
            "south": 40.94238737671616,
            "north": 48.07425211103379,
        },
        "filterState": {
            "sort": {
                "value": "globalrelevanceex"
            }
        },
        "isListVisible": True,
        "mapZoom": 6,
        "usersSearchTerm": "",
    }

    from urllib.parse import urlencode

    return (
        "https://www.zillow.com/homes/for_sale/?"
        + urlencode({
            "searchQueryState": json.dumps(state)
        })
    )


def get_state(url):
    query = parse_qs(urlsplit(url).query)
    return json.loads(query["searchQueryState"][0])


def test_decodes_existing_search_state(original_url):
    state = get_state(original_url)

    assert state["isMapVisible"] is True
    assert state["filterState"]["sort"]["value"] == (
        "globalrelevanceex"
    )


def test_adds_minimum_and_maximum_price(original_url):
    result = build_price_url(
        original_url,
        minimum=300000,
        maximum=500000,
    )

    state = get_state(result)

    assert state["filterState"]["price"] == {
        "min": 300000,
        "max": 500000,
    }


def test_preserves_map_bounds_and_sorting(original_url):
    original_state = get_state(original_url)

    result = build_price_url(
        original_url,
        minimum=300000,
        maximum=500000,
    )

    updated_state = get_state(result)

    assert updated_state["mapBounds"] == original_state["mapBounds"]
    assert (
        updated_state["filterState"]["sort"]
        == original_state["filterState"]["sort"]
    )
    assert updated_state["isMapVisible"] is True
    assert updated_state["isListVisible"] is True
    assert updated_state["mapZoom"] == 6


def test_updates_existing_price_filter(original_url):
    first_result = build_price_url(
        original_url,
        minimum=300000,
        maximum=500000,
    )

    second_result = build_price_url(
        first_result,
        minimum=300000,
        maximum=900000,
    )

    state = get_state(second_result)

    assert state["filterState"]["price"] == {
        "min": 300000,
        "max": 900000,
    }


def test_clears_existing_price_filter(original_url):
    filtered_url = build_price_url(
        original_url,
        minimum=300000,
        maximum=500000,
    )

    result = build_price_url(
        filtered_url,
        minimum=None,
        maximum=None,
    )

    state = get_state(result)

    assert "price" not in state["filterState"]


def test_supports_minimum_only(original_url):
    result = build_price_url(
        original_url,
        minimum=300000,
    )

    assert get_state(result)["filterState"]["price"] == {
        "min": 300000
    }


def test_supports_maximum_only(original_url):
    result = build_price_url(
        original_url,
        maximum=500000,
    )

    assert get_state(result)["filterState"]["price"] == {
        "max": 500000
    }


@pytest.mark.parametrize(
    ("minimum", "maximum"),
    [
        (-1, 500000),
        (300000, -1),
        (500000, 300000),
        ("300000", 500000),
        (300000, "500000"),
        (True, 500000),
        (300000, False),
        (1.5, 500000),
    ],
)
def test_rejects_invalid_price_values(
    original_url,
    minimum,
    maximum,
):
    with pytest.raises(ValueError):
        build_price_url(
            original_url,
            minimum=minimum,
            maximum=maximum,
        )


def test_rejects_non_zillow_url():
    with pytest.raises(ValueError):
        build_price_url(
            "https://example.com/homes/",
            minimum=300000,
            maximum=500000,
        )


def test_rejects_missing_search_state():
    with pytest.raises(ValueError):
        build_price_url(
            "https://www.zillow.com/homes/for_sale/",
            minimum=300000,
            maximum=500000,
        )


def test_rejects_malformed_search_state():
    with pytest.raises(ValueError):
        build_price_url(
            "https://www.zillow.com/homes/for_sale/"
            "?searchQueryState=not-json",
            minimum=300000,
            maximum=500000,
        )
