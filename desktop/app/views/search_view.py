from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton
from PySide6.QtWebEngineWidgets import QWebEngineView

from workflows.search.zillow_url_builder import (
    build_price_url,
    build_initial_price_url,
    build_property_type_url,
    build_filters_url,
)
from filter.sale.pipeline import apply_sale_filters_to_url


G8_OWNED_G6_COMMUTE_KEYS = frozenset({
    "travel_mode",
    "time_of_day",
})


def _extract_g6_filters(filters):
    """Build G6 input without mutating the original filter mapping."""
    if not filters:
        return {}

    g8_active = "sale_filters" in filters
    g6_filters = dict(filters)
    g6_filters.pop("sale_filters", None)

    if g8_active:
        for key in G8_OWNED_G6_COMMUTE_KEYS:
            g6_filters.pop(key, None)

    return g6_filters

class SearchView(QWidget):
    def __init__(self, browser_profile, parent=None):
        super().__init__(parent)
        self.browser_profile = browser_profile
        self.browser = QWebEngineView(self)
        self.browser_page = self.browser_profile.create_page(self.browser)
        self.browser.setPage(self.browser_page)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter website address")
        self.back_button = QPushButton("Back")
        self.forward_button = QPushButton("Forward")
        self.refresh_button = QPushButton("Refresh")
        self.go_button = QPushButton("Go")
        toolbar = QHBoxLayout()
        toolbar.addWidget(self.back_button)
        toolbar.addWidget(self.forward_button)
        toolbar.addWidget(self.refresh_button)
        toolbar.addWidget(self.url_bar, 1)
        toolbar.addWidget(self.go_button)
        layout = QVBoxLayout(self)
        layout.addLayout(toolbar)
        layout.addWidget(self.browser)

        self.back_button.clicked.connect(self.browser.back)
        self.forward_button.clicked.connect(self.browser.forward)
        self.refresh_button.clicked.connect(self.browser.reload)
        self.go_button.clicked.connect(self.navigate_to_url)
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.browser.urlChanged.connect(self.update_url_bar)
        self.browser.urlChanged.connect(self.update_navigation_buttons)
        self.browser.loadFinished.connect(
            lambda success: self.update_navigation_buttons()
        )
        self.update_navigation_buttons()

    def navigate_to_url(self):
        url_text = self.url_bar.text().strip()
        if not url_text.startswith(("http://", "https://")):
            url_text = "https://" + url_text
        self.navigate_to(url_text)

    def navigate_to(self, url):
        self.browser.setUrl(QUrl(url))

    def update_url_bar(self, url):
        self.url_bar.setText(url.toString())

    def update_navigation_buttons(self):
        history = self.browser.history()
        self.back_button.setEnabled(history.canGoBack())
        self.forward_button.setEnabled(history.canGoForward())

    def apply_price_filter(self, price):
        current_url = self.browser.url().toString()
        minimum = price.get("min")
        maximum = price.get("max")
        updated_url = build_price_url(
            current_url, minimum=minimum, maximum=maximum,
        )
        self.navigate_to(updated_url)
        return updated_url

    def _build_full_filter_url(self, current_url, search_settings, initial=False):
        price = search_settings.get("price", {})
        property_type = search_settings.get("property_type", "Any")
        filters = search_settings.get("filters", {})
        if not isinstance(price, dict) or not isinstance(filters, dict):
            raise TypeError("Search price and filters must be dictionaries.")
        minimum = price.get("min")
        maximum = price.get("max")
        if initial or "searchQueryState=" not in current_url:
            updated_url = build_initial_price_url(
                current_url, minimum=minimum, maximum=maximum,
            )
        else:
            updated_url = build_price_url(
                current_url, minimum=minimum, maximum=maximum,
            )
        updated_url = build_property_type_url(updated_url, property_type)

        g6_filters = _extract_g6_filters(filters)
        updated_url = build_filters_url(updated_url, g6_filters)

        # G8 receives the original, unmodified filter mapping.
        updated_url = apply_sale_filters_to_url(updated_url, filters)
        return updated_url

    def apply_search_filters(self, search_settings):
        current_url = self.browser.url().toString()
        if not current_url:
            current_url = "https://www.zillow.com/homes/"
        updated_url = self._build_full_filter_url(
            current_url, search_settings, initial=False
        )
        self.navigate_to(updated_url)
        return updated_url

    def open_search_results(self, search_settings):
        current_url = self.browser.url().toString()
        if not current_url:
            current_url = "https://www.zillow.com/homes/"
        updated_url = self._build_full_filter_url(
            current_url, search_settings, initial=True
        )
        self.navigate_to(updated_url)
        return updated_url
