import sys

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QFont
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QTreeWidget,
    QTreeWidgetItem,
    QTabWidget,
    QLabel,
    QToolButton,
    QFrame,
    QPlainTextEdit,
    QStackedWidget,
    QStatusBar,
    QToolBar,
    QSizePolicy,
)


class WorkspacePage(QWidget):
    """Placeholder editor page for the new workspace."""

    def __init__(self, title, description, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        heading = QLabel(title)
        heading.setObjectName("pageHeading")

        subtitle = QLabel(description)
        subtitle.setObjectName("pageDescription")
        subtitle.setWordWrap(True)

        layout.addWidget(heading)
        layout.addWidget(subtitle)
        layout.addStretch()


class ExplorerPanel(QWidget):
    """Collapsible workspace Explorer."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumWidth(190)
        self.setObjectName("explorerPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QLabel("EXPLORER")
        header.setObjectName("panelHeading")
        header.setContentsMargins(12, 12, 8, 12)

        layout.addWidget(header)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(16)
        self.tree.setAnimated(True)
        self.tree.setExpandsOnDoubleClick(False)
        self.tree.setObjectName("explorerTree")

        self._build_tree()

        self.tree.itemClicked.connect(self._handle_item_clicked)

        layout.addWidget(self.tree)

        self.item_requested = None

    def _build_tree(self):
        self.search_jobs = QTreeWidgetItem(
            self.tree, ["Search Jobs"]
        )
        self.search_jobs.setExpanded(True)

        self.sale = QTreeWidgetItem(
            self.search_jobs, ["Sale"]
        )

        self.sale_settings = QTreeWidgetItem(
            self.sale, ["Search Settings"]
        )
        self.sale_g6 = QTreeWidgetItem(
            self.sale, ["G6 Filters"]
        )
        self.sale_g8 = QTreeWidgetItem(
            self.sale, ["G8 Filters"]
        )

        g8_filters = [
            "F01 Monthly Payment",
            "F02 Beds & Baths",
            "F03 Listing Type",
            "F04 Listing Status",
            "F05 Tours",
            "F06 Garage",
            "F07 Basement",
            "F08 Single Story",
            "F09 Senior 55+",
            "F10 Amenities",
            "F11 Views",
            "F12 Commute",
            "F13 Price Reduction",
        ]

        for name in g8_filters:
            QTreeWidgetItem(self.sale_g8, [name])

        self.rent = QTreeWidgetItem(
            self.search_jobs, ["Rent"]
        )
        self.sold = QTreeWidgetItem(
            self.search_jobs, ["Sold"]
        )

        self.results = QTreeWidgetItem(
            self.tree, ["Results"]
        )
        self.queue = QTreeWidgetItem(
            self.tree, ["Scraping Queue"]
        )
        self.browser = QTreeWidgetItem(
            self.tree, ["Browser"]
        )
        self.history = QTreeWidgetItem(
            self.tree, ["History"]
        )

        self.sale.setExpanded(False)
        self.rent.setExpanded(False)
        self.sold.setExpanded(False)

    def _handle_item_clicked(self, item, column):
        # Clicking a parent expands/collapses it.
        if item.childCount() > 0:
            item.setExpanded(not item.isExpanded())
            return

        if self.item_requested:
            self.item_requested(item.text(0))


class ActivityBar(QWidget):
    """Narrow VS Code-inspired navigation strip."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedWidth(48)
        self.setObjectName("activityBar")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 8, 4, 8)
        layout.setSpacing(8)

        buttons = [
            ("▤", "Explorer"),
            ("⌕", "Search"),
            ("▦", "Results"),
            ("◷", "History"),
        ]

        for symbol, tooltip in buttons:
            button = QToolButton()
            button.setText(symbol)
            button.setToolTip(tooltip)
            button.setFixedSize(40, 40)
            button.setObjectName("activityButton")
            layout.addWidget(button)

        layout.addStretch()

        settings = QToolButton()
        settings.setText("⚙")
        settings.setToolTip("Settings")
        settings.setFixedSize(40, 40)
        settings.setObjectName("activityButton")
        layout.addWidget(settings)


class OutputPanel(QWidget):
    """Bottom panel for logs, errors and job events."""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 8)
        layout.setSpacing(6)

        tabs = QHBoxLayout()

        for name in ["OUTPUT", "LOGS", "ERRORS", "EVENTS"]:
            label = QLabel(name)
            label.setObjectName("outputTab")
            tabs.addWidget(label)

        tabs.addStretch()
        layout.addLayout(tabs)

        self.console = QPlainTextEdit()
        self.console.setReadOnly(True)
        self.console.setPlaceholderText(
            "Application output and scraping events will appear here."
        )
        self.console.setObjectName("console")

        layout.addWidget(self.console)

    def add_message(self, message):
        self.console.appendPlainText(message)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Property Data Studio")
        self.resize(1400, 900)
        self.setMinimumSize(1050, 650)

        self._build_interface()
        self._apply_theme()
        self._connect_signals()

        self.open_workspace(
            "Welcome",
            "Property Data Studio workspace. Select Sale, Rent or Sold "
            "from the Explorer to open its configuration."
        )

    def _build_interface(self):
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._build_toolbar()
        root.addWidget(self.toolbar)

        # Main horizontal workspace.
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter.setChildrenCollapsible(False)

        self.activity_bar = ActivityBar()
        self.explorer = ExplorerPanel()

        self.editor = QTabWidget()
        self.editor.setTabsClosable(True)
        self.editor.setMovable(True)
        self.editor.setDocumentMode(True)
        self.editor.setObjectName("editorTabs")

        self.editor.tabCloseRequested.connect(
            self._close_editor_tab
        )

        self.main_splitter.addWidget(self.activity_bar)
        self.main_splitter.addWidget(self.explorer)
        self.main_splitter.addWidget(self.editor)

        self.main_splitter.setSizes([48, 260, 1050])
        self.main_splitter.setStretchFactor(2, 1)

        root.addWidget(self.main_splitter, 1)

        # Bottom output panel and editor are vertically resizable.
        self.vertical_splitter = QSplitter(Qt.Orientation.Vertical)
        self.vertical_splitter.setChildrenCollapsible(False)

        self.vertical_splitter.addWidget(self.main_splitter)

        self.output_panel = OutputPanel()
        self.vertical_splitter.addWidget(self.output_panel)

        self.vertical_splitter.setSizes([650, 180])
        root.addWidget(self.vertical_splitter, 1)

        # Bottom status bar.
        self.status = QStatusBar()
        self.status.showMessage("Ready")
        self.setStatusBar(self.status)

        self.setCentralWidget(central)

    def _build_toolbar(self):
        self.toolbar = QToolBar("Main Toolbar")
        self.toolbar.setMovable(False)
        self.toolbar.setIconSize(QSize(16, 16))

        title = QLabel("  PROPERTY DATA STUDIO")
        title.setObjectName("toolbarTitle")
        self.toolbar.addWidget(title)

        self.toolbar.addSeparator()

        self.start_action = QAction("Start Scraping", self)
        self.start_action.setEnabled(False)
        self.toolbar.addAction(self.start_action)

        self.toolbar.addSeparator()

        self.toggle_explorer_action = QAction(
            "Toggle Explorer", self
        )
        self.toolbar.addAction(self.toggle_explorer_action)

        self.toggle_output_action = QAction(
            "Toggle Output", self
        )
        self.toolbar.addAction(self.toggle_output_action)

    def _connect_signals(self):
        self.explorer.item_requested = self._open_explorer_item

        self.toggle_explorer_action.triggered.connect(
            self._toggle_explorer
        )

        self.toggle_output_action.triggered.connect(
            self._toggle_output
        )

    def _open_explorer_item(self, name):
        descriptions = {
            "Sale": "Sale category configuration workspace.",
            "Rent": "Rent category configuration workspace.",
            "Sold": "Sold category configuration workspace.",
            "Search Settings": "Sale search configuration.",
            "G6 Filters": "General Sale search filters.",
            "G8 Filters": "Thirteen dedicated Sale filter groups.",
            "Results": "Scraping results workspace.",
            "Scraping Queue": "Sequential scraping job queue.",
            "Browser": "Manual Zillow browser workspace.",
            "History": "Previous scraping sessions and jobs.",
        }

        description = descriptions.get(
            name,
            f"Configuration workspace for {name}."
        )

        self.open_workspace(name, description)

    def open_workspace(self, title, description):
        # Reuse an existing tab with the same title.
        for index in range(self.editor.count()):
            if self.editor.tabText(index) == title:
                self.editor.setCurrentIndex(index)
                return

        page = WorkspacePage(title, description)
        index = self.editor.addTab(page, title)
        self.editor.setCurrentIndex(index)

    
    def _close_editor_tab(self, index):
        widget = self.editor.widget(index)

        if widget is None:
            return

        self.editor.removeTab(index)
        widget.deleteLater()


    def _toggle_explorer(self):
        self.explorer.setVisible(
            not self.explorer.isVisible()
        )

    def _toggle_output(self):
        self.output_panel.setVisible(
            not self.output_panel.isVisible()
        )

    def _apply_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #1e1e1e;
                color: #cccccc;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            QToolBar {
                background-color: #252526;
                border: none;
                spacing: 8px;
                padding: 5px;
            }

            QLabel#toolbarTitle {
                color: #ffffff;
                font-weight: bold;
            }

            QWidget#activityBar {
                background-color: #333333;
            }

            QToolButton#activityButton {
                color: #cccccc;
                background-color: transparent;
                border: none;
                font-size: 19px;
            }

            QToolButton#activityButton:hover {
                background-color: #454545;
            }

            QWidget#explorerPanel {
                background-color: #252526;
                border-right: 1px solid #111111;
            }

            QLabel#panelHeading {
                color: #bbbbbb;
                font-size: 9pt;
                font-weight: bold;
            }

            QTreeWidget#explorerTree {
                background-color: #252526;
                border: none;
                outline: none;
            }

            QTreeWidget::item {
                padding: 5px;
            }

            QTreeWidget::item:selected {
                background-color: #094771;
                color: white;
            }

            QTreeWidget::item:hover {
                background-color: #2a2d2e;
            }

            QTabWidget::pane {
                border: none;
                background-color: #1e1e1e;
            }

            QTabBar::tab {
                background-color: #2d2d2d;
                color: #aaaaaa;
                padding: 9px 16px;
                border-right: 1px solid #1e1e1e;
            }

            QTabBar::tab:selected {
                background-color: #1e1e1e;
                color: white;
                border-top: 2px solid #007acc;
            }

            QLabel#pageHeading {
                font-size: 22pt;
                font-weight: bold;
                color: #ffffff;
            }

            QLabel#pageDescription {
                color: #999999;
                font-size: 11pt;
            }

            QLabel#outputTab {
                color: #bbbbbb;
                font-size: 9pt;
                padding: 5px;
            }

            QPlainTextEdit#console {
                background-color: #181818;
                color: #cccccc;
                border: none;
                font-family: Consolas;
            }

            QStatusBar {
                background-color: #007acc;
                color: white;
            }

            QSplitter::handle {
                background-color: #111111;
            }

            QSplitter::handle:hover {
                background-color: #007acc;
            }
        """)


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
