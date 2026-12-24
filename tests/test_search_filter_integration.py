import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from unittest.mock import Mock, patch

from app.main_window import MainWindow


def test_main_window_connects_both_filter_signals():
    window = MainWindow.__new__(MainWindow)
    window.search_config_view = Mock()
    window.home_button = Mock()
    window.router_button = Mock()
    window.home_view = Mock()
    window.router_view = Mock()
    window._connect_signals()
    window.search_config_view.apply_filters_requested.connect.assert_called_once_with(
        window.apply_search_filters
    )
    window.search_config_view.view_results_requested.connect.assert_called_once_with(
        window.view_zillow_results
    )


def test_apply_search_filters_catches_type_error():
    window = MainWindow.__new__(MainWindow)
    window.search_view = Mock()
    window.search_view.apply_search_filters.side_effect = TypeError("bad filters")
    with patch("app.main_window.QMessageBox.warning") as warning, \
         patch.object(window, "show_page") as show_page:
        window.apply_search_filters({"price": {}, "property_type": "Any", "filters": {}})
    warning.assert_called_once()
    show_page.assert_not_called()


def test_view_results_catches_value_error():
    window = MainWindow.__new__(MainWindow)
    window.browser_profile = object()
    window.search_view = Mock()
    window.search_view.open_search_results.side_effect = ValueError("bad search")
    with patch("app.main_window.QMessageBox.warning") as warning, \
         patch.object(window, "show_page") as show_page:
        window.view_zillow_results({"price": {}, "property_type": "Any", "filters": {}})
    warning.assert_called_once()
    show_page.assert_not_called()
