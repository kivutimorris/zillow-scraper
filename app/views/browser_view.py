from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from core.browser_profile import BrowserProfile


class BrowserView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.browser_profile = BrowserProfile(self)
        self.browser = QWebEngineView(self)

        # Attach the persistent-profile page before navigation.
        self.browser_page = self.browser_profile.create_page(
            self.browser
        )
        self.browser.setPage(self.browser_page)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter a website address")

        self.go_button = QPushButton("Go")
        self.back_button = QPushButton("Back")
        self.forward_button = QPushButton("Forward")
        self.refresh_button = QPushButton("Refresh")

        navigation = QHBoxLayout()
        navigation.addWidget(self.back_button)
        navigation.addWidget(self.forward_button)
        navigation.addWidget(self.refresh_button)
        navigation.addWidget(self.url_bar, 1)
        navigation.addWidget(self.go_button)

        layout = QVBoxLayout(self)
        layout.addLayout(navigation)
        layout.addWidget(self.browser)

        self.go_button.clicked.connect(self.navigate_to_url)
        self.url_bar.returnPressed.connect(self.navigate_to_url)

        self.back_button.clicked.connect(self.browser.back)
        self.forward_button.clicked.connect(self.browser.forward)
        self.refresh_button.clicked.connect(self.browser.reload)

        self.browser.urlChanged.connect(
            lambda url: self.url_bar.setText(url.toString())
        )

        self.navigate_to("https://www.zillow.com/homes")

    def navigate_to_url(self):
        url_text = self.url_bar.text().strip()

        if not url_text.startswith(("http://", "https://")):
            url_text = "https://" + url_text

        self.navigate_to(url_text)

    def navigate_to(self, url):
        self.browser.setUrl(QUrl(url))
