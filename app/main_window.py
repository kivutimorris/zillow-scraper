from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QStackedWidget, QMessageBox,
)
from PySide6.QtCore import Qt

from app.views.home_view import HomeView
from app.views.router_view import RouterView
from app.views.search_view import SearchView
from core.browser_profile import BrowserProfile
from app.views.search_config_view import SearchConfigView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Property Data Studio")
        self.resize(1250, 820)
        self.pages = {}
        self.browser_profile = None
        self.search_view = None
        self.current_page_name = "Home"
        self._build_interface()
        self._connect_signals()
        self.show_page("Home")

    def _build_interface(self):
        root = QWidget()
        root_layout = QHBoxLayout(root)
        sidebar = QWidget()
        sidebar.setFixedWidth(210)
        sidebar_layout = QVBoxLayout(sidebar)
        app_title = QLabel("Property Data Studio")
        app_title.setWordWrap(True)
        app_title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            padding: 12px;
        """)
        sidebar_layout.addWidget(app_title)
        self.home_button = QPushButton("Home")
        self.router_button = QPushButton("Router")
        self.home_button.setMinimumHeight(42)
        self.router_button.setMinimumHeight(42)
        sidebar_layout.addWidget(self.home_button)
        sidebar_layout.addWidget(self.router_button)
        sidebar_layout.addStretch()

        self.stack = QStackedWidget()
        self.home_view = HomeView()
        self._add_page("Home", self.home_view)
        self.router_view = RouterView()
        self._add_page("Router", self.router_view)
        self.search_config_view = SearchConfigView()
        self._add_page("Property Search Configuration", self.search_config_view)
        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)

    def _connect_signals(self):
        self.home_button.clicked.connect(lambda: self.show_page("Home"))
        self.router_button.clicked.connect(lambda: self.show_page("Router"))
        self.home_view.launch_zillow.connect(self.launch_zillow)
        self.home_view.open_router.connect(lambda: self.show_page("Router"))
        self.router_view.back_requested.connect(lambda: self.show_page("Home"))
        self.router_view.property_search_requested.connect(
            lambda: self.show_page("Property Search Configuration")
        )
        self.search_config_view.back_requested.connect(
            lambda: self.show_page("Router")
        )
        self.search_config_view.apply_filters_requested.connect(
            self.apply_search_filters
        )
        self.search_config_view.view_results_requested.connect(
            self.view_zillow_results
        )

    def _add_page(self, name, widget):
        self.pages[name] = widget
        self.stack.addWidget(widget)

    def show_page(self, name):
        if name not in self.pages:
            raise ValueError(f"Unknown application page: {name}")
        self.current_page_name = name
        self.stack.setCurrentWidget(self.pages[name])

    def launch_zillow(self):
        target_url = self.home_view.default_page_url
        if self.browser_profile is None:
            self.browser_profile = BrowserProfile(self)
        if self.search_view is None:
            self.search_view = SearchView(self.browser_profile)
            self._add_page("Zillow", self.search_view)
        self.search_view.navigate_to(target_url)
        self.show_page("Zillow")

    def closeEvent(self, event):
        event.accept()

    def apply_search_filters(self, search_settings):
        if self.search_view is None:
            QMessageBox.warning(
                self, "Zillow Not Open",
                "Please launch Zillow before applying filters.",
            )
            return
        try:
            self.search_view.apply_search_filters(search_settings)
            self.show_page("Zillow")
        except (ValueError, TypeError) as error:
            QMessageBox.warning(self, "Unable to Apply Filters", str(error))

    def view_zillow_results(self, search_settings):
        if self.browser_profile is None:
            self.browser_profile = BrowserProfile(self)
        if self.search_view is None:
            self.search_view = SearchView(self.browser_profile)
            self._add_page("Zillow", self.search_view)
        try:
            self.search_view.open_search_results(search_settings)
            self.show_page("Zillow")
        except (ValueError, TypeError) as error:
            QMessageBox.warning(self, "Unable to Open Zillow Results", str(error))
