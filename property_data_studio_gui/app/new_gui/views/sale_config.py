from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QScrollArea, QGroupBox, QFormLayout, QLineEdit, QComboBox,
    QCheckBox, QRadioButton, QButtonGroup, QSpinBox, QDoubleSpinBox,
    QGridLayout, QMessageBox
)

def label(text, muted=False):
    w = QLabel(text)
    if muted: w.setObjectName("muted")
    return w

def combo(items, current=None):
    w = QComboBox()
    w.addItems(items)
    if current is not None:
        w.setCurrentText(current)
    return w

def check(text, checked=False):
    w = QCheckBox(text)
    w.setChecked(checked)
    return w

def number(minimum=0, maximum=10000000, decimals=0, value=None, prefix=""):
    w = QDoubleSpinBox() if decimals else QSpinBox()
    w.setRange(minimum, maximum)
    if decimals: w.setDecimals(decimals)
    if value is not None: w.setValue(value)
    if prefix: w.setPrefix(prefix)
    return w

def group(title, subtitle=None):
    box = QGroupBox(title)
    layout = QVBoxLayout(box)
    if subtitle:
        layout.addWidget(label(subtitle, True))
    return box, layout

class SaleConfigPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.widgets = {}
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0,0,0,0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        content = QWidget()
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setContentsMargins(28,24,28,28)
        self.content_layout.setSpacing(16)

        heading = QVBoxLayout()
        heading.addWidget(label("SALE SEARCH CONFIGURATION"))
        title = label("Sale Search Configuration")
        title.setObjectName("pageTitle")
        heading.addWidget(title)
        heading.addWidget(label("Configure the Sale search. Scroll to access all filter groups; Save remains fixed below.", True))
        self.content_layout.addLayout(heading)

        self._search_basics()
        self._g6_notice()
        self._g8_filters()
        self.content_layout.addStretch(1)
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

        footer = QFrame()
        footer.setObjectName("configFooter")
        foot = QHBoxLayout(footer)
        foot.setContentsMargins(24,12,24,12)
        foot.addWidget(label("Sale · Configuration"))
        foot.addStretch(1)
        self.save_button = QPushButton("Save Configuration")
        self.save_button.setObjectName("primary")
        self.save_button.clicked.connect(self.save)
        foot.addWidget(self.save_button)
        outer.addWidget(footer)

    def add_group(self, box):
        self.content_layout.addWidget(box)
        return box

    def _search_basics(self):
        box, lay = group("Search setup", "The Sale category uses the Zillow for-sale search route.")
        form = QFormLayout()
        self.widgets["location"] = QLineEdit()
        self.widgets["location"].setPlaceholderText("City, ZIP code, address or neighborhood")
        self.widgets["min_price"] = number(0, 100000000, prefix="$")
        self.widgets["max_price"] = number(0, 100000000, prefix="$")
        self.widgets["property_type"] = combo(["Any home type", "Houses", "Apartments", "Townhomes", "Condos", "Manufactured", "Lots/Land"])
        form.addRow("Location", self.widgets["location"])
        prices = QWidget(); prices_l = QHBoxLayout(prices); prices_l.setContentsMargins(0,0,0,0)
        prices_l.addWidget(self.widgets["min_price"]); prices_l.addWidget(label("to")); prices_l.addWidget(self.widgets["max_price"])
        form.addRow("Price range", prices)
        form.addRow("Home type", self.widgets["property_type"])
        lay.addLayout(form)
        self.add_group(box)

    def _g6_notice(self):
        box, lay = group("G6 · Existing Sale filter integration")
        note = label("G6 is recorded as closed in the repository sign-off. Its existing integration includes the approved six-file implementation and tests. This standalone redesign does not import or alter those source files. Additional G6 control details are intentionally not recreated from assumptions.")
        note.setWordWrap(True)
        lay.addWidget(note)
        status = label("Integration status: visual workspace prototype · production G6 wiring not connected")
        status.setObjectName("muted")
        lay.addWidget(status)
        self.add_group(box)

    def _g8_filters(self):
        intro = label("G8 · 13 documented Sale filters (F01–F13)")
        intro.setObjectName("sectionTitle")
        self.content_layout.addWidget(intro)

        # F01 Monthly Payment
        box, lay = group("F01 · Monthly Payment", "Numeric minimum and maximum; omit the mcp object when both are inactive.")
        form = QFormLayout()
        self.widgets["mcp_min"] = number(0,1000000,prefix="$")
        self.widgets["mcp_max"] = number(0,1000000,prefix="$")
        form.addRow("Minimum monthly payment", self.widgets["mcp_min"])
        form.addRow("Maximum monthly payment", self.widgets["mcp_max"])
        lay.addLayout(form); self.add_group(box)

        # F02 Beds & Baths
        box, lay = group("F02 · Beds & Baths", "Separate minimum selectors. Bathroom values retain the documented 1.5 increment.")
        form = QFormLayout()
        self.widgets["beds_min"] = combo(["Any","1+","2+","3+","4+","5+"])
        self.widgets["baths_min"] = combo(["Any","1+","1.5+","2+","3+","4+"])
        form.addRow("Bedrooms", self.widgets["beds_min"])
        form.addRow("Bathrooms", self.widgets["baths_min"])
        lay.addLayout(form); self.add_group(box)

        # F03 Listing Type
        box, lay = group("F03 · Listing Type", "Standard options are included by default; exclusion semantics differ from the two pre-market flags.")
        self.widgets["listing_type"] = {}
        grid = QGridLayout()
        for i, name in enumerate(["Owner posted","Agent listed","New construction","Foreclosures","Auctions"]):
            c=check(name, True); self.widgets["listing_type"][name]=c; grid.addWidget(c,i//2,i%2)
        lay.addLayout(grid)
        hidden = QGroupBox("See more · additional listing types")
        hidden_l=QVBoxLayout(hidden)
        for name in ["Foreclosed","Pre-foreclosures"]:
            c=check(name); self.widgets["listing_type"][name]=c; hidden_l.addWidget(c)
        lay.addWidget(hidden); self.add_group(box)

        # F04 Listing Status
        box, lay = group("F04 · Listing Status", "Active, Coming Soon and Zillow Preview use default-included semantics; special statuses are positive flags.")
        self.widgets["listing_status"]={}
        grid=QGridLayout()
        for i,name in enumerate(["Active","Coming Soon","Zillow Preview","Accepting backup offers","Pending & under contract"]):
            c=check(name, name in ["Active","Coming Soon","Zillow Preview"]); self.widgets["listing_status"][name]=c; grid.addWidget(c,i//2,i%2)
        lay.addLayout(grid); self.add_group(box)

        # F05 Tours
        box, lay = group("F05 · Tours", "Independent toggles; multiple options can be selected together.")
        self.widgets["tours"]={}
        for name in ["Must have open house","3D tour","Must have Showcase"]:
            c=check(name); self.widgets["tours"][name]=c; lay.addWidget(c)
        self.add_group(box)

        # F06 Parking spots and garage
        box, lay = group("F06 · Parking Spots", "Must-have garage is nested under Parking Spots and remains independent of the parking minimum.")
        form=QFormLayout()
        self.widgets["parking_spots"]=combo(["Any","1+","2+","3+","4+"])
        form.addRow("Parking spots",self.widgets["parking_spots"])
        lay.addLayout(form)
        self.widgets["garage"]=check("Must have garage")
        lay.addWidget(self.widgets["garage"]); self.add_group(box)

        # F07 Basement
        box, lay = group("F07 · Basement", "Preserve the parent/child relationship.")
        self.widgets["has_basement"]=check("Has basement")
        lay.addWidget(self.widgets["has_basement"])
        children=QWidget(); cl=QVBoxLayout(children); cl.setContentsMargins(24,0,0,0)
        self.widgets["basement_finished"]=check("Finished",True)
        self.widgets["basement_unfinished"]=check("Unfinished",True)
        cl.addWidget(self.widgets["basement_finished"]); cl.addWidget(self.widgets["basement_unfinished"])
        lay.addWidget(children)
        self.widgets["has_basement"].toggled.connect(children.setEnabled)
        self.add_group(box)

        # F08
        box, lay = group("F08 · Number of Stories")
        self.widgets["single_story"]=check("Single-story only")
        lay.addWidget(self.widgets["single_story"]); self.add_group(box)

        # F09
        box, lay = group("F09 · 55+ Communities", "Include is the default and serializes by omitting the 55plus key.")
        radios=QHBoxLayout(); self.widgets["senior_group"]=QButtonGroup(self)
        for i,(name,val) in enumerate([("Include","i"),("Don't show","e"),("Only show","o")]):
            r=QRadioButton(name); self.widgets["senior_group"].addButton(r,i); radios.addWidget(r)
            if val=="i": r.setChecked(True)
        lay.addLayout(radios); self.add_group(box)

        # F10
        box, lay = group("F10 · Popular Amenities", "Independent toggles. Waterfront uses the wat key.")
        self.widgets["amenities"]={}
        for name in ["Must have A/C","Must have pool","Waterfront"]:
            c=check(name); self.widgets["amenities"][name]=c; lay.addWidget(c)
        self.add_group(box)

        # F11
        box, lay = group("F11 · Views", "Independent toggles. Views → Water uses watv, distinct from Amenities → Waterfront (wat).")
        self.widgets["views"]={}
        for name in ["City","Mountain","Park","Water"]:
            c=check(name); self.widgets["views"][name]=c; lay.addWidget(c)
        self.add_group(box)

        # F12
        box, lay = group("F12 · Commute", "Destination text and resolved coordinates are separate. Coordinate resolution is not implemented in this prototype.")
        form=QFormLayout()
        self.widgets["commute_destination"]=QLineEdit()
        self.widgets["commute_destination"].setPlaceholderText("Enter address, city, state and ZIP code")
        self.widgets["commute_mode"]=combo(["Drive","Transit","Walk","Bike"])
        self.widgets["commute_time"]=combo(["Now","Rush hour","Off-peak"])
        self.widgets["commute_max"]=combo(["Any","15 min","30 min","45 min","60 min"])
        form.addRow("Commute location",self.widgets["commute_destination"])
        form.addRow("Travel mode",self.widgets["commute_mode"])
        form.addRow("Time of day",self.widgets["commute_time"])
        form.addRow("Maximum travel time",self.widgets["commute_max"])
        lay.addLayout(form); self.add_group(box)

        # F13
        box, lay = group("F13 · Price Reduction", "The repository inventory identifies this filter, but its detailed README/mapping was not retrievable during this build.")
        note=label("Control intentionally withheld pending the authoritative F13 control definition and exact URL-state mapping. No guessed options are presented.")
        note.setWordWrap(True); lay.addWidget(note); self.add_group(box)

    def save(self):
        QMessageBox.information(self, "Prototype", "Configuration is currently held in this window only. Persistent profile saving and URL-state integration are not connected.")
