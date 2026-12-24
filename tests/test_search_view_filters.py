import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from unittest.mock import Mock, patch

from app.views.search_view import SearchView


def make_view():
    view = SearchView.__new__(SearchView)
    view.browser = Mock()
    view.browser.url.return_value.toString.return_value = (
        "https://www.zillow.com/homes/for_sale/?searchQueryState=%7B%7D"
    )
    return view


def test_full_filter_build_order_and_single_navigation():
    view = make_view()
    calls = []
    with patch("app.views.search_view.build_initial_price_url", side_effect=lambda url, **kw: calls.append("price") or "price-url"), \
         patch("app.views.search_view.build_property_type_url", side_effect=lambda url, value: calls.append("property") or "property-url"), \
         patch("app.views.search_view.build_filters_url", side_effect=lambda url, filters: calls.append("filters") or "final-url"):
        result = view.open_search_results({
            "price": {"min": 100000},
            "property_type": "Houses",
            "filters": {"parking_spots": 2},
        })
    assert result == "final-url"
    assert calls == ["price", "property", "filters"]
    view.browser.setUrl.assert_called_once()


def test_apply_full_filters_uses_existing_price_builder():
    view = make_view()
    with patch("app.views.search_view.build_price_url", return_value="price-url") as price, \
         patch("app.views.search_view.build_property_type_url", return_value="property-url"), \
         patch("app.views.search_view.build_filters_url", return_value="final-url"):
        result = view.apply_search_filters({
            "price": {}, "property_type": "Any", "filters": {},
        })
    assert result == "final-url"
    price.assert_called_once()
    view.browser.setUrl.assert_called_once()


def test_apply_price_filter_compatibility_method_remains_available():
    view = make_view()
    with patch("app.views.search_view.build_price_url", return_value="legacy-url"):
        result = view.apply_price_filter({"min": 1})
    assert result == "legacy-url"
    view.browser.setUrl.assert_called_once()


def test_g8_empty_sale_filters_are_excluded_from_g6_and_passed_to_g8():
    view = make_view()
    filters = {
        "parking_spots": 2,
        "sale_filters": {},
    }

    with patch(
        "app.views.search_view.build_initial_price_url",
        return_value="price-url",
    ), patch(
        "app.views.search_view.build_property_type_url",
        return_value="property-url",
    ), patch(
        "app.views.search_view.build_filters_url",
        return_value="g6-url",
    ) as g6_builder, patch(
        "app.views.search_view.apply_sale_filters_to_url",
        return_value="g8-url",
    ) as g8_pipeline:
        result = view._build_full_filter_url(
            "https://www.zillow.com/homes/",
            {"price": {}, "property_type": "Any", "filters": filters},
            initial=True,
        )

    assert result == "g8-url"
    g6_builder.assert_called_once_with("property-url", {
        "parking_spots": 2,
    })
    g8_pipeline.assert_called_once()
    assert g8_pipeline.call_args.args[1] is filters


def test_g8_commute_ownership_excludes_legacy_commute_keys_from_g6():
    view = make_view()
    filters = {
        "parking_spots": 2,
        "travel_mode": "driving",
        "time_of_day": "rush_hour",
        "sale_filters": {
            "commute": {
                "mode": "transit",
            },
        },
    }

    with patch(
        "app.views.search_view.build_initial_price_url",
        return_value="price-url",
    ), patch(
        "app.views.search_view.build_property_type_url",
        return_value="property-url",
    ), patch(
        "app.views.search_view.build_filters_url",
        return_value="g6-url",
    ) as g6_builder, patch(
        "app.views.search_view.apply_sale_filters_to_url",
        return_value="g8-url",
    ):
        view._build_full_filter_url(
            "https://www.zillow.com/homes/",
            {"price": {}, "property_type": "Any", "filters": filters},
            initial=True,
        )

    g6_builder.assert_called_once_with("property-url", {
        "parking_spots": 2,
    })


def test_g8_pipeline_receives_original_filters_without_mutation():
    view = make_view()
    filters = {
        "parking_spots": 2,
        "travel_mode": "walking",
        "time_of_day": "off_peak",
        "sale_filters": {},
    }
    original_filters = {
        "parking_spots": 2,
        "travel_mode": "walking",
        "time_of_day": "off_peak",
        "sale_filters": {},
    }

    with patch(
        "app.views.search_view.build_initial_price_url",
        return_value="price-url",
    ), patch(
        "app.views.search_view.build_property_type_url",
        return_value="property-url",
    ), patch(
        "app.views.search_view.build_filters_url",
        return_value="g6-url",
    ), patch(
        "app.views.search_view.apply_sale_filters_to_url",
        return_value="g8-url",
    ) as g8_pipeline:
        view._build_full_filter_url(
            "https://www.zillow.com/homes/",
            {"price": {}, "property_type": "Any", "filters": filters},
            initial=True,
        )

    assert filters == original_filters
    assert g8_pipeline.call_args.args[1] is filters


def test_legacy_g6_commute_filters_are_preserved_without_sale_filters():
    view = make_view()
    filters = {
        "parking_spots": 2,
        "travel_mode": "driving",
        "time_of_day": "rush_hour",
    }

    with patch(
        "app.views.search_view.build_initial_price_url",
        return_value="price-url",
    ), patch(
        "app.views.search_view.build_property_type_url",
        return_value="property-url",
    ), patch(
        "app.views.search_view.build_filters_url",
        return_value="g6-url",
    ) as g6_builder, patch(
        "app.views.search_view.apply_sale_filters_to_url",
        return_value="g8-url",
    ):
        view._build_full_filter_url(
            "https://www.zillow.com/homes/",
            {"price": {}, "property_type": "Any", "filters": filters},
            initial=True,
        )

    g6_builder.assert_called_once_with("property-url", filters)


def test_g8_activation_does_not_silence_g6_unknown_filter_validation():
    view = make_view()
    filters = {
        "unexpected_filter": True,
        "sale_filters": {},
    }

    valid_zillow_url = (
        "https://www.zillow.com/homes/for_sale/?searchQueryState=%7B%7D"
    )

    with patch(
        "app.views.search_view.build_initial_price_url",
        return_value=valid_zillow_url,
    ), patch(
        "app.views.search_view.build_property_type_url",
        return_value=valid_zillow_url,
    ):
        with pytest.raises(ValueError, match="Unknown filter field"):
            view._build_full_filter_url(
                valid_zillow_url,
                {
                    "price": {},
                    "property_type": "Any",
                    "filters": filters,
                },
                initial=True,
            )

def test_g8_pipeline_runs_after_g6_builder():
    view = make_view()
    calls = []

    with patch(
        "app.views.search_view.build_initial_price_url",
        return_value="price-url",
    ), patch(
        "app.views.search_view.build_property_type_url",
        return_value="property-url",
    ), patch(
        "app.views.search_view.build_filters_url",
        side_effect=lambda url, filters: calls.append("g6") or "g6-url",
    ), patch(
        "app.views.search_view.apply_sale_filters_to_url",
        side_effect=lambda url, filters: calls.append("g8") or "g8-url",
    ):
        result = view._build_full_filter_url(
            "https://www.zillow.com/homes/",
            {
                "price": {},
                "property_type": "Any",
                "filters": {"sale_filters": {}},
            },
            initial=True,
        )

    assert result == "g8-url"
    assert calls == ["g6", "g8"]


def test_invalid_g8_input_prevents_browser_navigation():
    view = make_view()

    with patch(
        "app.views.search_view.build_price_url",
        return_value="price-url",
    ), patch(
        "app.views.search_view.build_property_type_url",
        return_value="property-url",
    ), patch(
        "app.views.search_view.build_filters_url",
        return_value="g6-url",
    ):
        with pytest.raises(ValueError):
            view.apply_search_filters({
                "price": {},
                "property_type": "Any",
                "filters": {
                    "sale_filters": [],
                },
            })

    view.browser.setUrl.assert_not_called()
