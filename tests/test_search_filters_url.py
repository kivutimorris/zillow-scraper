import json
from urllib.parse import parse_qs, urlsplit

import pytest

from workflows.search.zillow_url_builder import build_filters_url

BASE_STATE = {
    "pagination": {},
    "isMapVisible": False,
    "filterState": {
        "sort": {"value": "globalrelevanceex"},
        "price": {"min": 300000, "max": 500000},
        "sf": {"value": False},
        "gar": {"value": True},
        "custom": {"value": "keep"},
    },
    "isListVisible": True,
    "usersSearchTerm": "",
}
BASE_URL = "https://www.zillow.com/homes/for_sale/?foo=bar&searchQueryState=" + json.dumps(
    BASE_STATE, separators=(",", ":")
)


def decoded(url):
    query = parse_qs(urlsplit(url).query)
    return json.loads(query["searchQueryState"][0])


def applied(filters):
    return decoded(build_filters_url(BASE_URL, filters))


# 1-10: HOA
@pytest.mark.parametrize("hoa,expected", [
    (None, None), (0, {"max": 0}), (50, {"max": 50}), (100, {"max": 100}),
    (200, {"max": 200}), (500, {"max": 500}), (1000, {"max": 1000}),
    (2000, {"max": 2000}), (-1, "error"), (201, "error"),
])
def test_hoa_values_and_validation(hoa, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"max_hoa": hoa})
    else:
        fs = applied({"max_hoa": hoa})["filterState"]
        assert fs.get("hoa") == expected
        if expected is None:
            assert "nohoa" not in fs


# 11-15: Parking
@pytest.mark.parametrize("spots,expected", [(None, None), (1, {"min": 1}), (2, {"min": 2}), (4, {"min": 4}), (5, "error")])
def test_parking_spots_values(spots, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"parking_spots": spots})
    else:
        assert applied({"parking_spots": spots})["filterState"].get("parks") == expected


# 16-25: Square feet
@pytest.mark.parametrize("bounds,expected", [
    ({"min": None, "max": None}, None), ({"min": -1, "max": -1}, None),
    ({"min": 500, "max": None}, {"min": 500}),
    ({"min": None, "max": 7500}, {"max": 7500}),
    ({"min": 1000, "max": 2000}, {"min": 1000, "max": 2000}),
    ({"min": 1500, "max": 3000}, {"min": 1500, "max": 3000}),
    ({"min": 5000, "max": 7500}, {"min": 5000, "max": 7500}),
    ({"min": 750, "max": 750}, {"min": 750, "max": 750}),
    ({"min": 600, "max": None}, "error"),
    ({"min": 3000, "max": 1500}, "error"),
])
def test_square_feet_ranges(bounds, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"square_feet": bounds})
    else:
        assert applied({"square_feet": bounds})["filterState"].get("sqft") == expected


# 26-37: Lot size
@pytest.mark.parametrize("bounds,expected", [
    ({"min": None, "max": None}, None), ({"min": -1, "max": -1}, None),
    ({"min": 7500, "max": None}, {"min": 7500}),
    ({"min": None, "max": 10890}, {"max": 10890}),
    ({"min": 7500, "max": 10890}, {"min": 7500, "max": 10890}),
    ({"min": 7500, "max": 7500}, "error"),
    ({"min": 7000, "max": None}, "error"),
    ({"min": None, "max": 10000}, "error"),
    ({"min": 10890, "max": 7500}, "error"),
    ({"min": True, "max": None}, "type"),
    ({"min": 7500, "max": 10891}, "error"),
    ({"min": -1, "max": 10890}, {"max": 10890}),
])
def test_lot_size_ranges(bounds, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"lot_size": bounds})
    elif expected == "type":
        with pytest.raises(TypeError):
            build_filters_url(BASE_URL, {"lot_size": bounds})
    else:
        assert applied({"lot_size": bounds})["filterState"].get("lot") == expected


# 38-44: Year built
@pytest.mark.parametrize("bounds,expected", [
    ({"min": None, "max": None}, None), ({"min": 1000, "max": 9999}, {"min": 1000, "max": 9999}),
    ({"min": 2000, "max": None}, {"min": 2000}), ({"min": None, "max": 2020}, {"max": 2020}),
    ({"min": 999, "max": None}, "error"), ({"min": None, "max": 10000}, "error"),
    ({"min": 2020, "max": 2000}, "error"),
])
def test_year_built_ranges(bounds, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"year_built": bounds})
    else:
        assert applied({"year_built": bounds})["filterState"].get("built") == expected


# 45-55: Down payment
@pytest.mark.parametrize("amount,expected", [
    (None, None), (0, None), (1, {"value": 1}), (1000, {"value": 1000}),
    (12000, {"value": 12000}), (10000000, {"value": 10000000}),
    (-1, "error"), (10000001, "error"), (True, "type"), (1.5, "type"), ("1000", "type"),
])
def test_down_payment_values(amount, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"down_payment": amount})
    elif expected == "type":
        with pytest.raises(TypeError):
            build_filters_url(BASE_URL, {"down_payment": amount})
    else:
        state = applied({"down_payment": amount})
        assert state["filterState"].get("mcdp") == expected


# 56-59: Credit score
@pytest.mark.parametrize("score,expected", [
    (None, None), ("CS720_AND_ABOVE", {"value": "CS720_AND_ABOVE"}),
    ("CS660_719", {"value": "CS660_719"}), ("invalid", "error"),
])
def test_credit_score_values(score, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"credit_score": score})
    else:
        assert applied({"credit_score": score})["filterState"].get("mccs") == expected


# 60-64: Travel mode
@pytest.mark.parametrize("mode,expected", [(None, None), ("walking", {"value": "walking"}), ("drive", "error"), ("bicycling", "error"), (7, "type")])
def test_travel_mode_values(mode, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"travel_mode": mode})
    elif expected == "type":
        with pytest.raises(TypeError):
            build_filters_url(BASE_URL, {"travel_mode": mode})
    else:
        assert applied({"travel_mode": mode})["filterState"].get("comMode") == expected


# 65-69: Time of day
@pytest.mark.parametrize("value,expected", [(None, None), ("rushHour", {"value": "rushHour"}), ("now", "error"), ("morning", "error"), (False, "type")])
def test_time_of_day_values(value, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"time_of_day": value})
    elif expected == "type":
        with pytest.raises(TypeError):
            build_filters_url(BASE_URL, {"time_of_day": value})
    else:
        assert applied({"time_of_day": value})["filterState"].get("comTime") == expected


# 70-74: Days on Zillow
@pytest.mark.parametrize("value,expected", [(None, None), ("7", {"value": "7"}), ("1", "error"), ("14", "error"), (7, "type")])
def test_days_on_zillow_values(value, expected):
    if expected == "error":
        with pytest.raises(ValueError):
            build_filters_url(BASE_URL, {"days_on_zillow": value})
    elif expected == "type":
        with pytest.raises(TypeError):
            build_filters_url(BASE_URL, {"days_on_zillow": value})
    else:
        assert applied({"days_on_zillow": value})["filterState"].get("doz") == expected


# 75-87: URL parsing and preservation
@pytest.mark.parametrize("case", range(13))
def test_url_parsing_and_preservation(case):
    if case == 0:
        with pytest.raises(ValueError):
            build_filters_url("https://example.com/homes/?searchQueryState={}", {})
    elif case == 1:
        with pytest.raises(ValueError):
            build_filters_url("https://www.zillow.com/homes/", {})
    elif case == 2:
        with pytest.raises(ValueError):
            build_filters_url("https://www.zillow.com/homes/?searchQueryState=not-json", {})
    elif case == 3:
        with pytest.raises(ValueError):
            build_filters_url("https://www.zillow.com/homes/?searchQueryState=%5B%5D", {})
    elif case == 4:
        with pytest.raises(ValueError):
            build_filters_url("https://www.zillow.com/homes/?searchQueryState={}&searchQueryState={}", {})
    elif case == 5:
        with pytest.raises(ValueError):
            build_filters_url("ftp://www.zillow.com/homes/?searchQueryState=%7B%7D", {})
    elif case == 6:
        with pytest.raises(ValueError):
            build_filters_url("https://zillow.com.evil.test/homes/?searchQueryState=%7B%7D", {})
    elif case == 7:
        with pytest.raises(ValueError):
            build_filters_url("https://www.zillow.com/homes/?searchQueryState=%7B%7D", {"unknown": 1})
    elif case == 8:
        with pytest.raises(TypeError):
            build_filters_url(BASE_URL, None)
    elif case == 9:
        state = applied({})
        assert state["filterState"]["price"] == {"min": 300000, "max": 500000}
    elif case == 10:
        state = applied({})
        assert state["filterState"]["gar"] == {"value": True}
    elif case == 11:
        state = applied({})
        assert state["filterState"]["sort"] == {"value": "globalrelevanceex"}
    else:
        result = build_filters_url(BASE_URL, {})
        assert "foo=bar" in urlsplit(result).query
        assert urlsplit(result).fragment == ""


# 88-98: Combined filters
@pytest.mark.parametrize("case", range(11))
def test_combined_filters(case):
    combos = [
        {"max_hoa": 200, "parking_spots": 2},
        {"square_feet": {"min": 1500, "max": 3000}, "lot_size": {"min": 7500, "max": 10890}},
        {"year_built": {"min": 2000, "max": 2020}, "credit_score": "CS720_AND_ABOVE"},
        {"travel_mode": "walking", "time_of_day": "rushHour"},
        {"days_on_zillow": "7", "parking_spots": 3},
        {"max_hoa": 0, "include_incomplete_hoa": False},
        {"max_hoa": 200, "include_incomplete_hoa": False, "parking_spots": 2},
        {"down_payment": 20000, "credit_score": "CS660_719"},
        {"square_feet": {"min": 1000}, "year_built": {"max": 2020}},
        {"lot_size": {"max": 10890}, "travel_mode": "walking"},
        {"max_hoa": 500, "parking_spots": 4, "days_on_zillow": "7"},
    ]
    state = applied(combos[case])
    assert isinstance(state["filterState"], dict)
    assert state["filterState"]["price"] == {"min": 300000, "max": 500000}


# 99-104: Policy B

def test_down_payment_sets_top_level_list_price_active_false():
    state = applied({"down_payment": 20000})
    assert state["listPriceActive"] is False


def test_list_price_active_is_not_inserted_into_filter_state():
    state = applied({"down_payment": 20000})
    assert "listPriceActive" not in state["filterState"]


def test_down_payment_does_not_overwrite_property_type_flags():
    state = applied({"down_payment": 20000})
    assert state["filterState"]["sf"] == {"value": False}


def test_down_payment_does_not_overwrite_sort():
    state = applied({"down_payment": 20000})
    assert state["filterState"]["sort"] == {"value": "globalrelevanceex"}


def test_down_payment_and_price_preserve_both_under_policy_b():
    state = applied({"down_payment": 20000})
    assert state["filterState"]["price"] == {"min": 300000, "max": 500000}
    assert state["filterState"]["mcdp"] == {"value": 20000}


def test_clearing_down_payment_removes_mcdp_sets_list_price_active_true_and_preserves_price():
    state = applied({"down_payment": None})
    assert "mcdp" not in state["filterState"]
    assert state["listPriceActive"] is True
    assert state["filterState"]["price"] == {"min": 300000, "max": 500000}
