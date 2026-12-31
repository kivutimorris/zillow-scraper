from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QFrame,
)

from core.config_manager import ConfigManager


class HomeView(QWidget):

    launch_zillow = Signal()
    open_router = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.config = ConfigManager()

        self._build_interface()
        self._load_settings()
        self._connect_signals()

    @property
    def default_page_url(self):
        return self.config.default_zillow_url

    def _build_interface(self):
        layout = QVBoxLayout(self)

        title = QLabel("Welcome to Property Data Studio")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Your property research workspace"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Default page settings
        settings_card = QFrame()
        settings_card.setFrameShape(QFrame.Shape.StyledPanel)

        settings_layout = QVBoxLayout(settings_card)

        settings_title = QLabel("Default Zillow page")
        settings_title.setStyleSheet("font-weight: bold;")

        self.default_page_combo = QComboBox()

        self.default_page_combo.addItem("Search", "search")
        self.default_page_combo.addItem("Buy", "buy")
        self.default_page_combo.addItem("Rent", "rent")
        self.default_page_combo.addItem("Sell", "sell")

        settings_layout.addWidget(settings_title)
        settings_layout.addWidget(self.default_page_combo)

        layout.addWidget(settings_card)

        # Zillow launch
        launch_card = QFrame()
        launch_card.setFrameShape(QFrame.Shape.StyledPanel)

        launch_layout = QVBoxLayout(launch_card)

        launch_title = QLabel("Zillow")
        launch_title.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

        launch_description = QLabel(
            "Open Zillow using your saved default page."
        )

        self.launch_button = QPushButton("Launch Zillow")
        self.launch_button.setMinimumHeight(45)

        launch_layout.addWidget(launch_title)
        launch_layout.addWidget(launch_description)
        launch_layout.addWidget(self.launch_button)

        layout.addWidget(launch_card)

        self.router_button = QPushButton(
            "Software Applications / Router"
        )

        layout.addWidget(self.router_button)
        layout.addStretch()

    def _load_settings(self):
        selected = self.config.default_zillow_page

        index = self.default_page_combo.findData(selected)

        if index >= 0:
            self.default_page_combo.setCurrentIndex(index)

    def _connect_signals(self):
        self.launch_button.clicked.connect(
            self.launch_zillow.emit
        )

        self.router_button.clicked.connect(
            self.open_router.emit
        )

        self.default_page_combo.currentIndexChanged.connect(
            self._save_default_page
        )

    def _save_default_page(self):
        page = self.default_page_combo.currentData()

        if page:
            self.config.set_default_zillow_page(page)