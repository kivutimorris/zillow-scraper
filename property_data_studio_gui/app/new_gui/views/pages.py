from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox,
    QGroupBox, QFormLayout, QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
    QGridLayout, QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QTextBrowser, QProgressBar, QPlainTextEdit, QTabWidget, QFileDialog,
    QMessageBox, QDialog, QDialogButtonBox, QScrollArea, QSizePolicy
)

G8_FILTERS = [
    "F01 Monthly Payment", "F02 Beds & Baths", "F03 Listing Type",
    "F04 Listing Status", "F05 Tours", "F06 Garage", "F07 Basement",
    "F08 Single Story", "F09 Senior 55+", "F10 Amenities", "F11 Views",
    "F12 Commute", "F13 Price Reduction"
]

def heading(title, subtitle=""):
    box = QVBoxLayout()
    h = QLabel(title); h.setObjectName("pageHeading")
    box.addWidget(h)
    if subtitle:
        s = QLabel(subtitle); s.setObjectName("muted"); s.setWordWrap(True)
        box.addWidget(s)
    return box

class WelcomePage(QWidget):
    def __init__(self):
        super().__init__(); layout = QVBoxLayout(self); layout.setContentsMargins(30,28,30,24)
        layout.addLayout(heading("Welcome to Property Data Studio",
            "A focused workspace for configuring property searches, managing scraping sessions and reviewing results."))
        grid = QGridLayout(); grid.setSpacing(14)
        cards = [
            ("Search Jobs", "Configure Sale, Rent and Sold searches.", "Open Sale"),
            ("Scraping Queue", "Review the sequential job workflow.", "Open Queue"),
            ("Results", "Explore collected property records.", "Open Results"),
            ("Updates", "Review release notes and update availability.", "Open Updates"),
        ]
        for i,(title,desc,action) in enumerate(cards):
            frame=QFrame(); frame.setObjectName("card"); v=QVBoxLayout(frame)
            t=QLabel(title); t.setStyleSheet("font-size:14pt;font-weight:600;color:#fff")
            d=QLabel(desc); d.setWordWrap(True); d.setObjectName("muted")
            b=QPushButton(action); b.setProperty("target", title)
            v.addWidget(t); v.addWidget(d); v.addStretch(); v.addWidget(b)
            grid.addWidget(frame,i//2,i%2)
        layout.addLayout(grid); layout.addStretch()
        note=QLabel("Prototype mode · No live scraping connection is configured.")
        note.setObjectName("muted"); layout.addWidget(note)

class CategoryPage(QWidget):
    def __init__(self, category):
        super().__init__(); self.category=category
        outer=QVBoxLayout(self); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)

        # Scroll only the configuration content. Keep Save visible at the bottom.
        scroll=QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        content=QWidget(); layout=QVBoxLayout(content)
        layout.setContentsMargins(26,22,26,24); layout.setSpacing(16)
        layout.addLayout(heading(f"{category} Search Configuration",
            f"Configure the {category.lower()} search independently. Editor activation does not select this category for a scraping session."))

        self.enabled=QCheckBox(f"Include {category} in the next scraping session")
        layout.addWidget(self.enabled)
        formbox=QGroupBox("Search settings"); form=QFormLayout(formbox)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        self.location=QLineEdit(); self.location.setPlaceholderText("City, ZIP code or area")
        self.radius=QComboBox(); self.radius.addItems(["Default","5 miles","10 miles","25 miles","50 miles"])
        self.sort=QComboBox(); self.sort.addItems(["Recommended","Newest","Price: low to high","Price: high to low"])
        form.addRow("Location",self.location); form.addRow("Search radius",self.radius); form.addRow("Sort by",self.sort)
        layout.addWidget(formbox)

        if category=="Sale":
            g6=QGroupBox("G6 · General Sale filters"); g6l=QGridLayout(g6)
            self.g6_checks=[]
            # Keep these as prototype placeholders until the authoritative G6
            # filter documentation is available for exact labels and controls.
            for i,label in enumerate(["Price range","Property type","Home size","Lot size","Year built","HOA fees","Parking","Financing","Listing age","Commute"]):
                cb=QCheckBox(label); self.g6_checks.append(cb); g6l.addWidget(cb,i//2,i%2)
            layout.addWidget(g6)
            g8=QGroupBox("G8 · Sale-specific filters"); g8l=QGridLayout(g8)
            self.g8_checks=[]
            for i,label in enumerate(G8_FILTERS):
                cb=QCheckBox(label); self.g8_checks.append(cb); g8l.addWidget(cb,i//2,i%2)
            layout.addWidget(g8)
        else:
            pending=QLabel("Category-specific filter inventory is reserved for the corresponding G9 scope approval. No unapproved filter keys are exposed here.")
            pending.setWordWrap(True); pending.setObjectName("muted")
            box=QGroupBox("Additional filters"); v=QVBoxLayout(box); v.addWidget(pending); layout.addWidget(box)
        layout.addStretch(1)
        scroll.setWidget(content); outer.addWidget(scroll,1)

        footer=QWidget(); footer.setObjectName("configFooter")
        row=QHBoxLayout(footer); row.setContentsMargins(26,12,26,12); row.addStretch()
        save=QPushButton("Save")
        save.setMinimumWidth(120)
        save.clicked.connect(lambda: QMessageBox.information(self,"Prototype","Configuration is displayed in this GUI prototype; persistence is not connected."))
        row.addWidget(save); outer.addWidget(footer)

class QueuePage(QWidget):
    def __init__(self, on_start=None):
        super().__init__(); self.on_start=on_start
        layout=QVBoxLayout(self); layout.setContentsMargins(26,22,26,20)
        layout.addLayout(heading("Scraping Queue","One parent session; selected category jobs run sequentially in Sale → Rent → Sold order."))
        self.policy=QComboBox(); self.policy.addItems(["Continue queue after a job fails","Stop queue after a job fails"])
        form=QFormLayout(); form.addRow("Failure policy",self.policy); layout.addLayout(form)
        self.table=QTableWidget(3,4); self.table.setHorizontalHeaderLabels(["Queue position","Category","Status","Progress"])
        for r,(pos,cat) in enumerate([(1,"Sale"),(2,"Rent"),(3,"Sold")]):
            for c,val in enumerate([str(pos),cat,"Not selected","—"]): self.table.setItem(r,c,QTableWidgetItem(val))
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers); layout.addWidget(self.table)
        buttons=QHBoxLayout()
        self.start=QPushButton("Start Scraping"); self.pause=QPushButton("Pause Queue"); self.resume=QPushButton("Resume Queue")
        self.cancel=QPushButton("Cancel Current Job"); self.cancel_all=QPushButton("Cancel Remaining")
        for b in [self.start,self.pause,self.resume,self.cancel,self.cancel_all]: buttons.addWidget(b)
        layout.addLayout(buttons)
        self.progress=QProgressBar(); self.progress.setValue(0); layout.addWidget(self.progress)
        self.state=QLabel("Idle · Prototype controls do not launch a scraper."); self.state.setObjectName("muted"); layout.addWidget(self.state)
        self.start.clicked.connect(self._demo_start)
        self.pause.clicked.connect(lambda:self._set("Pause requested (UI demonstration only)."))
        self.resume.clicked.connect(lambda:self._set("Resume requested (UI demonstration only)."))
        self.cancel.clicked.connect(lambda:self._set("Current-job cancellation requested (UI demonstration only)."))
        self.cancel_all.clicked.connect(lambda:self._set("Remaining queue cancellation requested (UI demonstration only)."))
    def _set(self,msg): self.state.setText(msg)
    def _demo_start(self):
        self._set("Demo session preview: no scraping engine is connected.")
        QMessageBox.information(self,"Prototype queue","This button demonstrates the queue interface only. It does not contact Zillow or start a scraping job.")

class ResultsPage(QWidget):
    def __init__(self):
        super().__init__(); layout=QVBoxLayout(self); layout.setContentsMargins(26,22,26,20)
        layout.addLayout(heading("Results","Illustrative sample records. Live datasets are not connected."))
        top=QHBoxLayout(); self.scope=QComboBox(); self.scope.addItems(["All categories","Sale","Rent","Sold"])
        self.search=QLineEdit(); self.search.setPlaceholderText("Search sample results…")
        self.export=QPushButton("Export…"); top.addWidget(self.scope); top.addWidget(self.search,1); top.addWidget(self.export); layout.addLayout(top)
        self.table=QTableWidget(5,6); self.table.setHorizontalHeaderLabels(["Category","Address","Price","Beds","Baths","Status"])
        rows=[("Sale","Sample address, Austin TX","$425,000","3","2","Demo"),
              ("Rent","Sample address, Denver CO","$2,100/mo","2","2","Demo"),
              ("Sold","Sample address, Miami FL","$510,000","4","3","Demo"),
              ("Sale","Sample address, Dallas TX","$375,000","3","2","Demo"),
              ("Rent","Sample address, Seattle WA","$1,950/mo","1","1","Demo")]
        for r,row in enumerate(rows):
            for c,val in enumerate(row): self.table.setItem(r,c,QTableWidgetItem(val))
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers); layout.addWidget(self.table)
        self.search.textChanged.connect(self._filter); self.scope.currentTextChanged.connect(self._filter)
        self.export.clicked.connect(self._export)
    def _filter(self):
        q=self.search.text().lower(); scope=self.scope.currentText()
        for r in range(self.table.rowCount()):
            vals=[self.table.item(r,c).text() for c in range(self.table.columnCount())]
            self.table.setRowHidden(r, not ((scope=="All categories" or vals[0]==scope) and q in " ".join(vals).lower()))
    def _export(self):
        dlg=QDialog(self); dlg.setWindowTitle("Export Results"); v=QVBoxLayout(dlg)
        scope=QComboBox(); scope.addItems(["All categories","Sale","Rent","Sold"])
        fmt=QComboBox(); fmt.addItems(["CSV (.csv)","Excel (.xlsx)"])
        path=QLineEdit(); path.setPlaceholderText("Choose destination…")
        browse=QPushButton("Browse…")
        row=QHBoxLayout(); row.addWidget(path,1); row.addWidget(browse); v.addWidget(QLabel("Export scope")); v.addWidget(scope); v.addWidget(QLabel("Format")); v.addWidget(fmt); v.addLayout(row)
        browse.clicked.connect(lambda: path.setText(QFileDialog.getSaveFileName(dlg,"Export results","","CSV (*.csv);;Excel (*.xlsx)")[0]))
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel); v.addWidget(buttons)
        buttons.accepted.connect(dlg.accept); buttons.rejected.connect(dlg.reject)
        if dlg.exec()==QDialog.DialogCode.Accepted:
            QMessageBox.information(self,"Export prototype","The export dialog is a UI demonstration. Actual data export is not connected.")

class SimplePage(QWidget):
    def __init__(self,title,subtitle,body):
        super().__init__(); l=QVBoxLayout(self); l.setContentsMargins(26,22,26,20); l.addLayout(heading(title,subtitle))
        text=QLabel(body); text.setWordWrap(True); text.setObjectName("muted"); l.addWidget(text); l.addStretch()

class OutputPanel(QWidget):
    def __init__(self):
        super().__init__(); l=QVBoxLayout(self); l.setContentsMargins(8,4,8,8)
        tabs=QHBoxLayout()
        for t in ["OUTPUT","LOGS","ERRORS","EVENTS"]:
            x=QLabel(t); x.setStyleSheet("font-size:9pt;font-weight:600;color:#bbb;padding:4px 9px"); tabs.addWidget(x)
        tabs.addStretch(); l.addLayout(tabs)
        self.console=QPlainTextEdit(); self.console.setReadOnly(True); self.console.setPlaceholderText("Application messages, job logs, errors and lifecycle events appear here.")
        l.addWidget(self.console)
    def log(self,msg): self.console.appendPlainText(msg)
