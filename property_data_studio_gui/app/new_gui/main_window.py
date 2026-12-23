from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFrame, QPushButton,
    QLabel, QSplitter, QTreeWidget, QTreeWidgetItem, QTabWidget,
    QPlainTextEdit, QSizePolicy, QStackedWidget
)
from app.new_gui.views.sale_config import SaleConfigPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Property Data Studio")
        self.resize(1440, 940)
        root=QWidget(); self.setCentralWidget(root)
        layout=QVBoxLayout(root); layout.setContentsMargins(0,0,0,0); layout.setSpacing(0)

        top=QFrame(); top.setObjectName("topBar")
        top_l=QHBoxLayout(top); top_l.setContentsMargins(16,6,16,6)
        brand=QLabel("◈  PROPERTY DATA STUDIO"); brand.setStyleSheet("font-weight:700; letter-spacing:1px;")
        top_l.addWidget(brand); top_l.addStretch(1)
        top_l.addWidget(QLabel("Workspace  /  Sale Search"))
        layout.addWidget(top)

        body=QSplitter(Qt.Horizontal); body.setHandleWidth(3)
        activity=QFrame(); activity.setObjectName("activityBar"); activity.setFixedWidth(54)
        act_l=QVBoxLayout(activity); act_l.setContentsMargins(0,8,0,8); act_l.setSpacing(4)
        self.search_btn=QPushButton("⌕"); self.search_btn.setObjectName("activity"); self.search_btn.setCheckable(True); self.search_btn.setToolTip("Search")
        self.files_btn=QPushButton("▤"); self.files_btn.setObjectName("activity"); self.files_btn.setToolTip("Explorer")
        self.history_btn=QPushButton("◷"); self.history_btn.setObjectName("activity"); self.history_btn.setToolTip("History")
        for b in [self.search_btn,self.files_btn,self.history_btn]: act_l.addWidget(b)
        act_l.addStretch(1)
        body.addWidget(activity)

        explorer=QFrame(); explorer.setObjectName("explorer"); explorer.setMinimumWidth(210); explorer.setMaximumWidth(340)
        ex_l=QVBoxLayout(explorer); ex_l.setContentsMargins(10,12,10,10)
        ex_l.addWidget(QLabel("EXPLORER"))
        self.tree=QTreeWidget(); self.tree.setHeaderHidden(True); self.tree.setIndentation(14)
        jobs=QTreeWidgetItem(["SEARCH JOBS"]); jobs.setExpanded(True)
        sale=QTreeWidgetItem(jobs,["Sale"]); sale.setExpanded(True)
        QTreeWidgetItem(sale,["Search Configuration"])
        g6=QTreeWidgetItem(sale,["G6 · Existing filters"])
        g8=QTreeWidgetItem(sale,["G8 · Verified Sale filters"]); g8.setExpanded(True)
        for name in ["F01 Monthly Payment","F02 Beds & Baths","F03 Listing Type","F04 Listing Status","F05 Tours","F06 Parking Spots","F07 Basement","F08 Number of Stories","F09 55+ Communities","F10 Popular Amenities","F11 Views","F12 Commute","F13 Price Reduction"]:
            QTreeWidgetItem(g8,[name])
        QTreeWidgetItem(jobs,["Rent"]); QTreeWidgetItem(jobs,["Sold"])
        ex_l.addWidget(self.tree,1)
        body.addWidget(explorer)

        center=QWidget(); c_l=QVBoxLayout(center); c_l.setContentsMargins(0,0,0,0); c_l.setSpacing(0)
        self.tabs=QTabWidget(); self.tabs.setTabsClosable(True); self.tabs.tabCloseRequested.connect(self.close_tab)
        self.sale_page=SaleConfigPage()
        self.tabs.addTab(self.sale_page,"Sale Search Configuration")
        c_l.addWidget(self.tabs,1)
        output=QFrame(); output.setObjectName("explorer")
        out_l=QVBoxLayout(output); out_l.setContentsMargins(12,6,12,6)
        out_head=QHBoxLayout(); out_head.addWidget(QLabel("OUTPUT")); out_head.addStretch(1)
        self.output_toggle=QPushButton("Hide"); out_head.addWidget(self.output_toggle)
        out_l.addLayout(out_head)
        self.output=QPlainTextEdit(); self.output.setMaximumHeight(105); self.output.setReadOnly(True)
        self.output.setPlainText("Property Data Studio prototype ready. No scraping engine is connected.")
        out_l.addWidget(self.output)
        self.output_toggle.clicked.connect(self.toggle_output)
        c_l.addWidget(output)
        self.output_frame=output
        body.addWidget(center)
        body.setStretchFactor(0,0); body.setStretchFactor(1,0); body.setStretchFactor(2,1)
        body.setSizes([54,250,1136])
        layout.addWidget(body,1)

        status=QFrame(); status.setObjectName("statusBar")
        st=QHBoxLayout(status); st.setContentsMargins(12,3,12,3)
        st.addWidget(QLabel("●  Prototype")); st.addStretch(1); st.addWidget(QLabel("Sale  |  G8 filter controls  |  No live scraping"))
        layout.addWidget(status)

        self.search_btn.clicked.connect(self.open_sale)
        self.files_btn.clicked.connect(lambda: self.tree.setVisible(not self.tree.isVisible()))
        self.history_btn.clicked.connect(lambda: self.log("History workspace is reserved for a future increment."))
        self.tree.itemDoubleClicked.connect(self.tree_open)
        self.search_btn.setChecked(True)

    def open_sale(self):
        self.search_btn.setChecked(True)
        self.tabs.setCurrentWidget(self.sale_page)

    def tree_open(self,item,column):
        if item.text(0) in ("Sale","Search Configuration","G6 · Existing filters","G8 · Verified Sale filters") or item.text(0).startswith("F"):
            self.open_sale()

    def close_tab(self,index):
        if self.tabs.count() <= 1:
            return
        self.tabs.removeTab(index)

    def toggle_output(self):
        visible=self.output.isVisible()
        self.output.setVisible(not visible)
        self.output_toggle.setText("Show" if visible else "Hide")

    def log(self,message):
        self.output.appendPlainText(message)
