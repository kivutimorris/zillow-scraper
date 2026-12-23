from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel,QToolButton,QTreeWidget,QTreeWidgetItem,QHBoxLayout,QSplitter,QTabWidget,QStatusBar,QToolBar,QPlainTextEdit,QSizePolicy

class ActivityBar(QWidget):
    def __init__(self,navigate):
        super().__init__(); self.setObjectName("activityBar"); self.setFixedWidth(48)
        l=QVBoxLayout(self); l.setContentsMargins(4,8,4,8); l.setSpacing(8)
        for glyph,name in [("▤","Explorer"),("⌕","Search"),("▦","Results"),("◷","History"),("⬡","Premium Extensions"),("↻","Updates")]:
            b=QToolButton(); b.setText(glyph); b.setToolTip(name); b.setObjectName("activityButton"); b.clicked.connect(lambda checked=False,n=name:navigate(n)); l.addWidget(b)
        l.addStretch()
        b=QToolButton(); b.setText("⚙"); b.setToolTip("Settings"); b.setObjectName("activityButton"); b.clicked.connect(lambda:navigate("Settings")); l.addWidget(b)

class Explorer(QWidget):
    def __init__(self,navigate):
        super().__init__(); self.setObjectName("explorerPanel"); self.setMinimumWidth(190)
        l=QVBoxLayout(self); l.setContentsMargins(0,0,0,0)
        h=QLabel("EXPLORER"); h.setObjectName("panelHeading"); h.setContentsMargins(12,12,8,12); l.addWidget(h)
        self.tree=QTreeWidget(); self.tree.setHeaderHidden(True); self.tree.setIndentation(16); self.tree.setAnimated(True); self.tree.setExpandsOnDoubleClick(False); l.addWidget(self.tree)
        def node(parent,label,key=None):
            x=QTreeWidgetItem(parent,[label]); x.setData(0,Qt.ItemDataRole.UserRole,key or label); return x
        root=node(self.tree,"Search Jobs","Search Jobs"); root.setExpanded(True)
        sale=node(root,"Sale","Sale"); node(sale,"Search Settings","Sale"); node(sale,"G6 Filters","G6 Filters"); g8=node(sale,"G8 Filters","G8 Filters")
        for f in ["F01 Monthly Payment","F02 Beds & Baths","F03 Listing Type","F04 Listing Status","F05 Tours","F06 Garage","F07 Basement","F08 Single Story","F09 Senior 55+","F10 Amenities","F11 Views","F12 Commute","F13 Price Reduction"]: node(g8,f,"G8 Filters")
        node(sale,"Search Profiles","Search Profiles")
        node(root,"Rent","Rent"); node(root,"Sold","Sold")
        q=node(self.tree,"Scraping Queue","Scraping Queue"); node(q,"Current Session","Scraping Queue"); node(q,"Completed Jobs","Scraping Queue"); node(q,"Failed Jobs","Scraping Queue")
        r=node(self.tree,"Results","Results")
        for x in ["Sale Results","Rent Results","Sold Results","Combined Results"]: node(r,x,"Results")
        node(self.tree,"Browser","Browser"); node(self.tree,"History","History")
        node(self.tree,"Premium Extensions","Premium Extensions"); node(self.tree,"Updates","Updates")
        self.tree.itemClicked.connect(lambda item,col: self._clicked(item,navigate))
    def _clicked(self,item,navigate):
        if item.childCount(): item.setExpanded(not item.isExpanded())
        else: navigate(item.data(0,Qt.ItemDataRole.UserRole))

class Shell(QWidget):
    def __init__(self,navigate):
        super().__init__(); self.split=QSplitter(Qt.Orientation.Horizontal); self.split.setChildrenCollapsible(False)
        self.activity=ActivityBar(navigate); self.explorer=Explorer(navigate)
        self.split.addWidget(self.activity); self.split.addWidget(self.explorer)
        self.split.setSizes([48,255]); self.split.setStretchFactor(1,0)
