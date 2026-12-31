from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
)


class RouterView(QWidget):

    back_requested = Signal()
    property_search_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)

        title = QLabel("Software Applications")
        title.setStyleSheet(
            "font-size: 26px; font-weight: bold;"
        )

        description = QLabel(
            "Manage and access your installed software applications."
        )

        self.property_search_button = QPushButton(
            "Property Search Configuration"
        )
        self.property_search_button.setMinimumHeight(45)

        self.back_button = QPushButton("Back to Home")

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.property_search_button)
        layout.addStretch()
        layout.addWidget(self.back_button)

        self.property_search_button.clicked.connect(
            self.property_search_requested.emit
        )

        self.back_button.clicked.connect(
            self.back_requested.emit
        )
