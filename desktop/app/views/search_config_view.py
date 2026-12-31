from collections.abc import Mapping

from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIntValidator, QDoubleValidator
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
    QPushButton, QComboBox, QLineEdit, QMessageBox, QInputDialog,
    QGroupBox, QCheckBox, QScrollArea,
)

from core.search_profile_manager import SearchProfileManager
from workflows.search.zillow_url_builder import (
    ALLOWED_MAX_HOA, ALLOWED_PARKING_SPOTS, ALLOWED_SQFT_VALUES,
    ALLOWED_LOT_MIN_VALUES, ALLOWED_LOT_MAX_VALUES,
    ALLOWED_CREDIT_SCORES, ALLOWED_TRAVEL_MODES,
    ALLOWED_TIME_OF_DAY, ALLOWED_DAYS_ON_ZILLOW,
)


class SearchConfigView(QWidget):
    back_requested = Signal()
    apply_filters_requested = Signal(dict)
    view_results_requested = Signal(dict)

    LISTING_TYPE_KEYS = {
        "by_owner": "fsbo",
        "by_agent": "fsba",
        "new_construction": "nc",
        "foreclosure": "fore",
        "auction": "auc",
        "hidden_foreclosed": "pmf",
        "pre_foreclosure": "pf",
    }

    LISTING_TYPE_DEFAULTS = {
        "by_owner": True,
        "by_agent": True,
        "new_construction": True,
        "foreclosure": True,
        "auction": True,
        "hidden_foreclosed": False,
        "pre_foreclosure": False,
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.profile_manager = SearchProfileManager()
        self.current_profile_id = None
        self._loaded_down_payment_present = False
        self._loaded_down_payment = None
        self._loaded_sale_filters_present = False
        self._g8_active = False
        self._loading_g8_profile = False
        self._build_interface()
        self._connect_signals()
        self.refresh_profiles()

    @staticmethod
    def _add_optional_int_items(combo, values):
        combo.addItem("Any", None)
        for value in values:
            combo.addItem(f"{value:,}", value)

    @staticmethod
    def _optional_combo_value(combo):
        return combo.currentData()

    def _build_interface(self):
        layout = QVBoxLayout(self)

        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)

        scroll_area.setWidget(content_widget)

        title = QLabel("Property Search Configuration")
        title.setStyleSheet("font-size: 25px; font-weight: bold;")
        description = QLabel(
            "Configure and save reusable Zillow search profiles."
        )

        profile_group = QGroupBox("Search Profiles")
        profile_layout = QVBoxLayout(profile_group)
        self.profile_combo = QComboBox()
        profile_buttons = QHBoxLayout()
        self.new_button = QPushButton("New")
        self.save_button = QPushButton("Save")
        self.duplicate_button = QPushButton("Duplicate")
        self.rename_button = QPushButton("Rename")
        self.delete_button = QPushButton("Delete")
        for button in (
            self.new_button,
            self.save_button,
            self.duplicate_button,
            self.rename_button,
            self.delete_button,
        ):
            profile_buttons.addWidget(button)
        profile_layout.addWidget(self.profile_combo)
        profile_layout.addLayout(profile_buttons)

        settings_group = QGroupBox("Search Settings")
        settings_layout = QFormLayout(settings_group)
        self.property_type_combo = QComboBox()
        self.property_type_combo.addItems(
            SearchProfileManager.PROPERTY_TYPES
        )
        self.export_format_combo = QComboBox()
        self.export_format_combo.addItem("Excel (.xlsx)", "xlsx")
        self.export_format_combo.addItem("CSV (.csv)", "csv")
        settings_layout.addRow(
            "Property type:", self.property_type_combo
        )
        settings_layout.addRow(
            "Export format:", self.export_format_combo
        )

        filters_group = QGroupBox("Zillow Filters")
        filters_layout = QVBoxLayout(filters_group)

        price_group = QGroupBox("Price Range")
        price_layout = QFormLayout(price_group)
        self.min_price_input = QLineEdit()
        self.min_price_input.setPlaceholderText("No minimum")
        self.min_price_input.setValidator(
            QIntValidator(0, 2_000_000_000, self)
        )
        self.max_price_input = QLineEdit()
        self.max_price_input.setPlaceholderText("No maximum")
        self.max_price_input.setValidator(
            QIntValidator(0, 2_000_000_000, self)
        )
        price_layout.addRow(
            "Minimum price ($):", self.min_price_input
        )
        price_layout.addRow(
            "Maximum price ($):", self.max_price_input
        )
        filters_layout.addWidget(price_group)

        hoa_group = QGroupBox("HOA and Parking")
        hoa_layout = QFormLayout(hoa_group)
        self.max_hoa_combo = QComboBox()
        self._add_optional_int_items(
            self.max_hoa_combo, ALLOWED_MAX_HOA
        )
        self.include_incomplete_hoa_checkbox = QCheckBox(
            "Include listings with incomplete HOA information"
        )
        self.include_incomplete_hoa_checkbox.setChecked(True)
        self.parking_spots_combo = QComboBox()
        self._add_optional_int_items(
            self.parking_spots_combo, ALLOWED_PARKING_SPOTS
        )
        hoa_layout.addRow(
            "Maximum HOA ($/month):", self.max_hoa_combo
        )
        hoa_layout.addRow(
            "", self.include_incomplete_hoa_checkbox
        )
        hoa_layout.addRow(
            "Minimum parking spots:", self.parking_spots_combo
        )
        filters_layout.addWidget(hoa_group)

        size_group = QGroupBox("Property Size")
        size_layout = QFormLayout(size_group)
        self.min_square_feet_combo = QComboBox()
        self.max_square_feet_combo = QComboBox()
        self._add_optional_int_items(
            self.min_square_feet_combo, ALLOWED_SQFT_VALUES
        )
        self._add_optional_int_items(
            self.max_square_feet_combo, ALLOWED_SQFT_VALUES
        )
        self.min_lot_size_combo = QComboBox()
        self.max_lot_size_combo = QComboBox()
        self._add_optional_int_items(
            self.min_lot_size_combo, ALLOWED_LOT_MIN_VALUES
        )
        self._add_optional_int_items(
            self.max_lot_size_combo, ALLOWED_LOT_MAX_VALUES
        )
        size_layout.addRow(
            "Minimum square feet:", self.min_square_feet_combo
        )
        size_layout.addRow(
            "Maximum square feet:", self.max_square_feet_combo
        )
        size_layout.addRow(
            "Minimum lot size (sq ft):", self.min_lot_size_combo
        )
        size_layout.addRow(
            "Maximum lot size (sq ft):", self.max_lot_size_combo
        )
        filters_layout.addWidget(size_group)

        year_group = QGroupBox("Year Built")
        year_layout = QFormLayout(year_group)
        self.min_year_built_input = QLineEdit()
        self.min_year_built_input.setPlaceholderText("Any")
        self.min_year_built_input.setValidator(
            QIntValidator(1000, 9999, self)
        )
        self.max_year_built_input = QLineEdit()
        self.max_year_built_input.setPlaceholderText("Any")
        self.max_year_built_input.setValidator(
            QIntValidator(1000, 9999, self)
        )
        year_layout.addRow(
            "Minimum year:", self.min_year_built_input
        )
        year_layout.addRow(
            "Maximum year:", self.max_year_built_input
        )
        filters_layout.addWidget(year_group)

        finance_group = QGroupBox("Financing")
        finance_layout = QFormLayout(finance_group)
        self.down_payment_input = QLineEdit()
        self.down_payment_input.setPlaceholderText("Not selected")
        self.down_payment_input.setValidator(
            QIntValidator(0, 10_000_000, self)
        )
        self.credit_score_combo = QComboBox()
        self.credit_score_combo.addItem("Any", None)
        for value in ALLOWED_CREDIT_SCORES:
            self.credit_score_combo.addItem(
                value.replace("_", " "), value
            )
        finance_layout.addRow(
            "Down payment ($):", self.down_payment_input
        )
        finance_layout.addRow(
            "Credit score:", self.credit_score_combo
        )
        filters_layout.addWidget(finance_group)

        commute_group = QGroupBox("Commute and Listing Age")
        commute_layout = QFormLayout(commute_group)
        self.travel_mode_combo = QComboBox()
        self.travel_mode_combo.addItem("Any", None)
        self.travel_mode_combo.addItem("Walking", "walking")
        self.time_of_day_combo = QComboBox()
        self.time_of_day_combo.addItem("Any", None)
        self.time_of_day_combo.addItem("Rush hour", "rushHour")
        self.days_on_zillow_combo = QComboBox()
        self.days_on_zillow_combo.addItem("Any", None)
        self.days_on_zillow_combo.addItem("Last 7 days", "7")
        commute_layout.addRow(
            "Travel mode:", self.travel_mode_combo
        )
        commute_layout.addRow(
            "Time of day:", self.time_of_day_combo
        )
        commute_layout.addRow(
            "Days on Zillow:", self.days_on_zillow_combo
        )
        filters_layout.addWidget(commute_group)

        self._build_g8_interface(filters_layout)

        self.apply_filters_button = QPushButton("Apply Filters")
        self.apply_filters_button.setMinimumHeight(38)
        self.view_results_button = QPushButton("View Zillow Results")
        self.view_results_button.setMinimumHeight(42)

        extraction_group = QGroupBox("Extraction Fields")
        extraction_layout = QVBoxLayout(extraction_group)
        extraction_description = QLabel(
            "The two requested property values will be configured here."
        )
        extraction_description.setWordWrap(True)
        extraction_layout.addWidget(extraction_description)

        self.status_label = QLabel("")
        self.back_button = QPushButton("Back to Router")
        content_layout.addWidget(title)
        content_layout.addWidget(description)
        content_layout.addWidget(profile_group)
        content_layout.addWidget(settings_group)
        content_layout.addWidget(filters_group)
        content_layout.addWidget(extraction_group)
        content_layout.addStretch()

        action_layout = QHBoxLayout()
        action_layout.addWidget(self.apply_filters_button)
        action_layout.addWidget(self.view_results_button)

        layout.addWidget(scroll_area, 1)
        layout.addLayout(action_layout)
        layout.addWidget(self.status_label)
        layout.addWidget(self.back_button)

    def _connect_signals(self):
        self.profile_combo.currentIndexChanged.connect(
            self.load_selected_profile
        )
        self.new_button.clicked.connect(self.create_profile)
        self.save_button.clicked.connect(self.save_profile)
        self.duplicate_button.clicked.connect(self.duplicate_profile)
        self.rename_button.clicked.connect(self.rename_profile)
        self.delete_button.clicked.connect(self.delete_profile)
        self.back_button.clicked.connect(self.back_requested.emit)
        self.apply_filters_button.clicked.connect(self.apply_filters)
        self.view_results_button.clicked.connect(self.view_results)

        self._connect_g8_activation_signals()

    def refresh_profiles(self, selected_id=None):
        profiles = self.profile_manager.get_all()
        self.profile_combo.blockSignals(True)
        self.profile_combo.clear()
        selected_index = 0
        for index, profile in enumerate(profiles):
            self.profile_combo.addItem(
                profile["name"], profile["id"]
            )
            if profile["id"] == selected_id:
                selected_index = index
        self.profile_combo.setCurrentIndex(selected_index)
        self.profile_combo.blockSignals(False)
        self.load_selected_profile()

    def _set_combo_data(self, combo, value):
        index = combo.findData(value)
        combo.setCurrentIndex(index if index >= 0 else 0)

    def _set_range_combo(
        self, minimum_combo, maximum_combo, bounds
    ):
        bounds = bounds or {}
        self._set_combo_data(
            minimum_combo, bounds.get("min")
        )
        self._set_combo_data(
            maximum_combo, bounds.get("max")
        )

    def load_selected_profile(self, index=None):
        profile_id = self.profile_combo.currentData()
        if not profile_id:
            return

        profile = self.profile_manager.get(profile_id)
        if profile is None:
            return

        self.current_profile_id = profile["id"]
        settings = profile["settings"]

        self.property_type_combo.setCurrentText(
            settings.get("property_type", "Any")
        )
        export_index = self.export_format_combo.findData(
            settings.get("export_format", "xlsx")
        )
        if export_index >= 0:
            self.export_format_combo.setCurrentIndex(export_index)

        filters = settings.get("filters") or {}
        if not isinstance(filters, Mapping):
            raise TypeError("Profile filters must be a mapping.")

        price = filters.get("price") or {}
        if not isinstance(price, Mapping):
            raise TypeError("Profile price filters must be a mapping.")

        self.min_price_input.setText(
            str(price.get("min"))
            if price.get("min") is not None else ""
        )
        self.max_price_input.setText(
            str(price.get("max"))
            if price.get("max") is not None else ""
        )

        self._set_combo_data(
            self.max_hoa_combo, filters.get("max_hoa")
        )
        self.include_incomplete_hoa_checkbox.setChecked(
            filters.get("include_incomplete_hoa", True)
        )
        self._set_combo_data(
            self.parking_spots_combo, filters.get("parking_spots")
        )
        self._set_range_combo(
            self.min_square_feet_combo,
            self.max_square_feet_combo,
            filters.get("square_feet"),
        )
        self._set_range_combo(
            self.min_lot_size_combo,
            self.max_lot_size_combo,
            filters.get("lot_size"),
        )

        year = filters.get("year_built") or {}
        if not isinstance(year, Mapping):
            raise TypeError("Profile year_built must be a mapping.")

        self.min_year_built_input.setText(
            str(year.get("min"))
            if year.get("min") is not None else ""
        )
        self.max_year_built_input.setText(
            str(year.get("max"))
            if year.get("max") is not None else ""
        )

        self._loaded_down_payment_present = (
            "down_payment" in filters
        )
        self._loaded_down_payment = filters.get("down_payment")
        self.down_payment_input.setText(
            str(self._loaded_down_payment)
            if self._loaded_down_payment is not None else ""
        )

        self._set_combo_data(
            self.credit_score_combo, filters.get("credit_score")
        )
        self._set_combo_data(
            self.travel_mode_combo, filters.get("travel_mode")
        )
        self._set_combo_data(
            self.time_of_day_combo, filters.get("time_of_day")
        )
        self._set_combo_data(
            self.days_on_zillow_combo, filters.get("days_on_zillow")
        )

        self._load_sale_filters(filters)

        self.status_label.setText(
            f"Loaded profile: {profile['name']}"
        )

    def _read_int(
        self, widget, label, minimum=None, maximum=None
    ):
        raw = widget.text().strip()
        if not raw:
            return None

        try:
            value = int(raw)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"{label} must be an integer."
            ) from error

        if minimum is not None and value < minimum:
            raise ValueError(
                f"{label} must be at least {minimum}."
            )
        if maximum is not None and value > maximum:
            raise ValueError(
                f"{label} must be no greater than {maximum}."
            )
        return value

    def _collect_filter_values(self, existing):
        filters = {
            key: value
            for key, value in existing.items()
            if key != "price"
        }

        simple = {
            "max_hoa": self.max_hoa_combo.currentData(),
            "parking_spots": self.parking_spots_combo.currentData(),
            "credit_score": self.credit_score_combo.currentData(),
            "travel_mode": self.travel_mode_combo.currentData(),
            "time_of_day": self.time_of_day_combo.currentData(),
            "days_on_zillow": self.days_on_zillow_combo.currentData(),
        }

        for key, value in simple.items():
            if value is None:
                filters.pop(key, None)
            else:
                filters[key] = value

        if self.max_hoa_combo.currentData() is not None:
            filters["include_incomplete_hoa"] = (
                self.include_incomplete_hoa_checkbox.isChecked()
            )
        else:
            filters.pop("include_incomplete_hoa", None)

        for key, minimum_combo, maximum_combo in (
            (
                "square_feet",
                self.min_square_feet_combo,
                self.max_square_feet_combo,
            ),
            (
                "lot_size",
                self.min_lot_size_combo,
                self.max_lot_size_combo,
            ),
        ):
            bounds = {}
            minimum = minimum_combo.currentData()
            maximum = maximum_combo.currentData()

            if (
                minimum is not None
                and maximum is not None
                and minimum > maximum
            ):
                raise ValueError(
                    f"{key} minimum cannot exceed maximum."
                )

            if minimum is not None:
                bounds["min"] = minimum
            if maximum is not None:
                bounds["max"] = maximum

            if bounds:
                filters[key] = bounds
            else:
                filters.pop(key, None)

        year_min = self._read_int(
            self.min_year_built_input,
            "Minimum year",
            1000,
            9999,
        )
        year_max = self._read_int(
            self.max_year_built_input,
            "Maximum year",
            1000,
            9999,
        )

        if (
            year_min is not None
            and year_max is not None
            and year_max < year_min
        ):
            raise ValueError(
                "Maximum year built cannot be lower than minimum year built."
            )

        year = {}
        if year_min is not None:
            year["min"] = year_min
        if year_max is not None:
            year["max"] = year_max

        if year:
            filters["year_built"] = year
        else:
            filters.pop("year_built", None)

        down_text = self.down_payment_input.text().strip()
        if down_text:
            down_payment = self._read_int(
                self.down_payment_input,
                "Down payment",
                0,
                10_000_000,
            )
            filters["down_payment"] = down_payment
        elif self._loaded_down_payment_present:
            filters["down_payment"] = None
        else:
            filters.pop("down_payment", None)

        return filters

    @staticmethod
    def _sale_section(filters, section):
        raw = filters.get(section)

        if raw is None:
            return {}

        if not isinstance(raw, Mapping):
            raise ValueError(
                f"sale_filters['{section}'] must be a mapping."
            )

        return raw

    def _load_sale_filters(self, filters):
        self._loading_g8_profile = True

        try:
            self._loaded_sale_filters_present = (
                "sale_filters" in filters
            )
            self._g8_active = self._loaded_sale_filters_present

            sale = filters.get("sale_filters")
            if sale is None:
                sale = {}
            elif not isinstance(sale, Mapping):
                raise ValueError(
                    "sale_filters must be a mapping or None."
                )

            payment = self._sale_section(
                sale, "monthly_payment"
            )
            self.monthly_payment_min_input.setText(
                str(payment.get("minimum"))
                if payment.get("minimum") is not None else ""
            )
            self.monthly_payment_max_input.setText(
                str(payment.get("maximum"))
                if payment.get("maximum") is not None else ""
            )

            beds = self._sale_section(sale, "beds_baths")
            self._set_combo_data(
                self.minimum_bedrooms_combo,
                beds.get("minimum_bedrooms"),
            )
            self._set_combo_data(
                self.minimum_bathrooms_combo,
                beds.get("minimum_bathrooms"),
            )

            listing_type = sale.get("listing_type")
            if listing_type is None:
                listing_type = {}
            elif not isinstance(listing_type, Mapping):
                raise ValueError(
                    "sale_filters['listing_type'] must be a mapping."
                )

            selections = listing_type.get(
                "selections", listing_type
            )
            if selections is None:
                selections = {}
            elif not isinstance(selections, Mapping):
                raise ValueError(
                    "Listing type selections must be a mapping."
                )

            for ui_key, api_key in self.LISTING_TYPE_KEYS.items():
                default = self.LISTING_TYPE_DEFAULTS[ui_key]
                raw_value = selections.get(api_key)

                if isinstance(raw_value, Mapping):
                    checked = raw_value.get("value", default)
                elif raw_value is None:
                    checked = default
                else:
                    checked = raw_value

                if not isinstance(checked, bool):
                    raise ValueError(
                        f"Listing type '{api_key}' must be boolean."
                    )

                self.listing_type_controls[ui_key].setChecked(
                    checked
                )

            listing_status = sale.get("listing_status")
            if isinstance(listing_status, Mapping):
                listing_status = listing_status.get("status")
            self._set_combo_data(
                self.listing_status_combo, listing_status
            )

            tours = self._sale_section(sale, "tours")
            self._set_tri_checkbox(
                self.open_house_checkbox,
                tours.get("open_house"),
            )
            self._set_tri_checkbox(
                self.tour_3d_checkbox,
                tours.get("tour_3d"),
            )
            self._set_tri_checkbox(
                self.showcase_checkbox,
                tours.get("showcase"),
            )

            parking = self._sale_section(sale, "parking")
            self._set_tri_checkbox(
                self.has_garage_checkbox,
                parking.get("has_garage"),
            )

            basement = self._sale_section(sale, "basement")
            self._set_tri_checkbox(
                self.has_basement_checkbox,
                basement.get("has_basement"),
            )
            self._set_tri_checkbox(
                self.finished_basement_checkbox,
                basement.get("finished"),
            )
            self._set_tri_checkbox(
                self.unfinished_basement_checkbox,
                basement.get("unfinished"),
            )

            single_story = self._sale_section(
                sale, "single_story"
            )
            self._set_tri_checkbox(
                self.single_story_checkbox,
                single_story.get("single_story_only"),
            )

            senior = sale.get("senior_55_plus")
            if isinstance(senior, Mapping):
                senior = senior.get("mode")
            self._set_combo_data(
                self.senior_55_plus_combo, senior
            )

            amenities = self._sale_section(sale, "amenities")
            self._set_tri_checkbox(
                self.amenity_ac_checkbox, amenities.get("ac")
            )
            self._set_tri_checkbox(
                self.amenity_pool_checkbox, amenities.get("pool")
            )
            self._set_tri_checkbox(
                self.amenity_waterfront_checkbox,
                amenities.get("waterfront"),
            )

            views = self._sale_section(sale, "views")
            self._set_tri_checkbox(
                self.view_city_checkbox, views.get("city")
            )
            self._set_tri_checkbox(
                self.view_mountain_checkbox,
                views.get("mountain"),
            )
            self._set_tri_checkbox(
                self.view_park_checkbox, views.get("park")
            )
            self._set_tri_checkbox(
                self.view_water_checkbox, views.get("water")
            )

            commute = self._sale_section(sale, "commute")
            destination = commute.get("destination")

            if destination is None:
                destination = {}
            elif not isinstance(destination, Mapping):
                raise ValueError(
                    "Commute destination must be a mapping."
                )

            self.commute_destination_input.setText(
                str(destination.get("text") or "")
            )
            self.commute_latitude_input.setText(
                str(destination.get("latitude"))
                if destination.get("latitude") is not None else ""
            )
            self.commute_longitude_input.setText(
                str(destination.get("longitude"))
                if destination.get("longitude") is not None else ""
            )

            self._set_combo_data(
                self.commute_mode_combo,
                commute.get("mode", "driving"),
            )
            self._set_combo_data(
                self.commute_time_combo,
                commute.get("time", "now"),
            )
            self._set_combo_data(
                self.commute_max_minutes_combo,
                commute.get("max_minutes"),
            )

            reduction = self._sale_section(
                sale, "price_reduction"
            )
            self._set_tri_checkbox(
                self.price_reduction_checkbox,
                reduction.get("only_price_reduction"),
            )

        finally:
            self._loading_g8_profile = False

    def _collect_sale_filters(self):
        sale = {}

        # F01 — Monthly payment
        minimum_payment = self._read_int(
            self.monthly_payment_min_input,
            "Minimum monthly payment",
            1,
            2_000_000_000,
        )
        maximum_payment = self._read_int(
            self.monthly_payment_max_input,
            "Maximum monthly payment",
            1,
            2_000_000_000,
        )

        if (
            minimum_payment is not None
            and maximum_payment is not None
            and maximum_payment < minimum_payment
        ):
            raise ValueError(
                "Maximum monthly payment cannot be lower than minimum."
            )

        sale["monthly_payment"] = {
            "minimum": minimum_payment,
            "maximum": maximum_payment,
        }

        # F02 — Beds and baths
        sale["beds_baths"] = {
            "minimum_bedrooms": (
                self.minimum_bedrooms_combo.currentData()
            ),
            "minimum_bathrooms": (
                self.minimum_bathrooms_combo.currentData()
            ),
        }

        # F03 — Listing type
        selections = {}
        for ui_key, api_key in self.LISTING_TYPE_KEYS.items():
            checked = self.listing_type_controls[
                ui_key
            ].isChecked()
            default = self.LISTING_TYPE_DEFAULTS[ui_key]

            if default:
                if not checked:
                    selections[api_key] = {"value": False}
            elif checked:
                selections[api_key] = True

        sale["listing_type"] = {
            "selections": selections,
        }

        # F04 — Listing status
        sale["listing_status"] = (
            self.listing_status_combo.currentData()
        )

        # F05 — Tours
        sale["tours"] = {
            "open_house": self._tri_checkbox_value(
                self.open_house_checkbox
            ),
            "tour_3d": self._tri_checkbox_value(
                self.tour_3d_checkbox
            ),
            "showcase": self._tri_checkbox_value(
                self.showcase_checkbox
            ),
        }

        # F06 — Garage. Independent of G6 parking_spots.
        sale["parking"] = {
            "has_garage": self._tri_checkbox_value(
                self.has_garage_checkbox
            ),
        }

        # F07 — Basement
        has_basement = self._tri_checkbox_value(
            self.has_basement_checkbox
        )
        finished = self._tri_checkbox_value(
            self.finished_basement_checkbox
        )
        unfinished = self._tri_checkbox_value(
            self.unfinished_basement_checkbox
        )

        if has_basement is not True and (
            finished is True or unfinished is True
        ):
            raise ValueError(
                "Select 'Has basement' before selecting finished "
                "or unfinished basement."
            )

        sale["basement"] = {
            "has_basement": has_basement,
            "finished": finished,
            "unfinished": unfinished,
        }

        # F08 — Single story
        sale["single_story"] = {
            "single_story_only": self._tri_checkbox_value(
                self.single_story_checkbox
            ),
        }

        # F09 — Senior 55+
        sale["senior_55_plus"] = (
            self.senior_55_plus_combo.currentData()
        )

        # F10 — Amenities
        sale["amenities"] = {
            "ac": self._tri_checkbox_value(
                self.amenity_ac_checkbox
            ),
            "pool": self._tri_checkbox_value(
                self.amenity_pool_checkbox
            ),
            "waterfront": self._tri_checkbox_value(
                self.amenity_waterfront_checkbox
            ),
        }

        # F11 — Views
        sale["views"] = {
            "city": self._tri_checkbox_value(
                self.view_city_checkbox
            ),
            "mountain": self._tri_checkbox_value(
                self.view_mountain_checkbox
            ),
            "park": self._tri_checkbox_value(
                self.view_park_checkbox
            ),
            "water": self._tri_checkbox_value(
                self.view_water_checkbox
            ),
        }

        # F12 — Commute
        destination_text = (
            self.commute_destination_input.text().strip()
        )
        latitude_text = (
            self.commute_latitude_input.text().strip()
        )
        longitude_text = (
            self.commute_longitude_input.text().strip()
        )

        mode = self.commute_mode_combo.currentData()
        time = self.commute_time_combo.currentData()
        max_minutes = self.commute_max_minutes_combo.currentData()

        coordinate_fields_present = bool(
            latitude_text or longitude_text
        )

        if destination_text:
            if not latitude_text or not longitude_text:
                raise ValueError(
                    "Enter both commute destination coordinates."
                )

            try:
                latitude = float(latitude_text)
                longitude = float(longitude_text)
            except ValueError as error:
                raise ValueError(
                    "Commute coordinates must be valid numbers."
                ) from error

            if not -90 <= latitude <= 90:
                raise ValueError(
                    "Commute latitude must be between -90 and 90."
                )
            if not -180 <= longitude <= 180:
                raise ValueError(
                    "Commute longitude must be between -180 and 180."
                )

            destination = {
                "text": destination_text,
                "latitude": latitude,
                "longitude": longitude,
            }

            commute = {
                "destination": destination,
            }

            if mode != "driving":
                commute["mode"] = mode
            if time != "now":
                commute["time"] = time
            if max_minutes is not None:
                commute["max_minutes"] = max_minutes

            sale["commute"] = commute

        else:
            if coordinate_fields_present:
                raise ValueError(
                    "Enter a commute destination or clear both coordinates."
                )

            if (
                mode != "driving"
                or time != "now"
                or max_minutes is not None
            ):
                raise ValueError(
                    "Enter a commute destination before configuring "
                    "commute mode, time, or duration."
                )

            sale["commute"] = {}

        # F13 — Price reduction
        sale["price_reduction"] = {
            "only_price_reduction": self._tri_checkbox_value(
                self.price_reduction_checkbox
            ),
        }

        return sale

    def collect_settings(self):
        profile = self.profile_manager.get(
            self.current_profile_id
        )
        if profile is None:
            raise ValueError("No search profile is selected.")

        settings = profile["settings"]
        settings["property_type"] = (
            self.property_type_combo.currentText()
        )
        settings["export_format"] = (
            self.export_format_combo.currentData()
        )

        existing = dict(settings.get("filters") or {})

        price_min = self._read_int(
            self.min_price_input,
            "Minimum price",
            0,
            2_000_000_000,
        )
        price_max = self._read_int(
            self.max_price_input,
            "Maximum price",
            0,
            2_000_000_000,
        )

        if (
            price_min is not None
            and price_max is not None
            and price_max < price_min
        ):
            raise ValueError(
                "Maximum price cannot be lower than minimum price."
            )

        price = {}
        if price_min is not None:
            price["min"] = price_min
        if price_max is not None:
            price["max"] = price_max

        if price:
            existing["price"] = price
        else:
            existing.pop("price", None)

        filter_values = self._collect_filter_values(existing)

        # Preserve legacy profiles without sale_filters until the
        # user explicitly activates G8.
        if (
            self._loaded_sale_filters_present
            or self._g8_active
        ):
            filter_values["sale_filters"] = (
                self._collect_sale_filters()
            )
        else:
            filter_values.pop("sale_filters", None)

        settings["filters"] = {
            **filter_values,
            **({"price": price} if price else {}),
        }

        return settings

    def _build_payload(self):
        settings = self.collect_settings()
        stored_filters = settings.get("filters") or {}
        price = dict(stored_filters.get("price") or {})
        filters = {
            key: value
            for key, value in stored_filters.items()
            if key != "price"
        }

        return {
            "price": price,
            "property_type": settings.get(
                "property_type", "Any"
            ),
            "filters": filters,
        }

    def create_profile(self):
        name, accepted = QInputDialog.getText(
            self,
            "New Search Profile",
            "Enter profile name:",
        )
        if not accepted:
            return

        try:
            profile = self.profile_manager.create(name)
            self.refresh_profiles(profile["id"])
            self.status_label.setText(
                f"Created profile: {profile['name']}"
            )
        except ValueError as error:
            QMessageBox.warning(
                self, "Profile Error", str(error)
            )

    def save_profile(self):
        if not self.current_profile_id:
            return False

        profile = self.profile_manager.get(
            self.current_profile_id
        )

        try:
            updated = self.profile_manager.update(
                self.current_profile_id,
                profile["name"],
                self.collect_settings(),
            )
            self.refresh_profiles(updated["id"])
            self.status_label.setText(
                f"Saved profile: {updated['name']}"
            )
            return True
        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self, "Save Error", str(error)
            )
            return False

    def duplicate_profile(self):
        if not self.current_profile_id:
            return

        name, accepted = QInputDialog.getText(
            self,
            "Duplicate Profile",
            "Enter name for the copy:",
        )
        if not accepted:
            return

        try:
            if not self.save_profile():
                return

            profile = self.profile_manager.duplicate(
                self.current_profile_id, name
            )
            self.refresh_profiles(profile["id"])
        except ValueError as error:
            QMessageBox.warning(
                self, "Duplicate Error", str(error)
            )

    def rename_profile(self):
        if not self.current_profile_id:
            return

        profile = self.profile_manager.get(
            self.current_profile_id
        )
        name, accepted = QInputDialog.getText(
            self,
            "Rename Profile",
            "New profile name:",
            text=profile["name"],
        )
        if not accepted:
            return

        try:
            updated = self.profile_manager.rename(
                self.current_profile_id, name
            )
            self.refresh_profiles(updated["id"])
        except ValueError as error:
            QMessageBox.warning(
                self, "Rename Error", str(error)
            )

    def delete_profile(self):
        if not self.current_profile_id:
            return

        answer = QMessageBox.question(
            self,
            "Delete Profile",
            "Are you sure you want to delete this profile?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.profile_manager.delete(
                self.current_profile_id
            )
            self.refresh_profiles()
        except ValueError as error:
            QMessageBox.warning(
                self, "Delete Error", str(error)
            )

    def apply_filters(self):
        if not self.current_profile_id:
            QMessageBox.warning(
                self,
                "Apply Filters",
                "Please select a search profile first.",
            )
            return

        try:
            payload = self._build_payload()
            profile = self.profile_manager.get(
                self.current_profile_id
            )
            updated = self.profile_manager.update(
                self.current_profile_id,
                profile["name"],
                self.collect_settings(),
            )
            self.refresh_profiles(updated["id"])
            self.status_label.setText(
                f"Applying filters from: {updated['name']}"
            )
            self.apply_filters_requested.emit(payload)
        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self, "Apply Filters", str(error)
            )

    def view_results(self):
        if not self.current_profile_id:
            QMessageBox.warning(
                self,
                "View Zillow Results",
                "Please select a search profile first.",
            )
            return

        try:
            payload = self._build_payload()
            profile = self.profile_manager.get(
                self.current_profile_id
            )
            if profile is None:
                raise ValueError(
                    "The selected profile could not be found."
                )

            updated = self.profile_manager.update(
                self.current_profile_id,
                profile["name"],
                self.collect_settings(),
            )
            self.refresh_profiles(updated["id"])
            self.view_results_requested.emit(payload)
        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self, "View Zillow Results", str(error)
            )

    def _make_tri_checkbox(self, label):
        checkbox = QCheckBox(label)
        checkbox.setTristate(True)
        checkbox.setCheckState(
            Qt.CheckState.PartiallyChecked
        )
        return checkbox

    def _build_g8_interface(self, filters_layout):
        group = QGroupBox(
            "Additional Zillow For Sale Filters (G8)"
        )
        layout = QVBoxLayout(group)

        # F01 — Monthly payment
        payment_group = QGroupBox("Monthly Payment")
        payment_form = QFormLayout(payment_group)

        self.monthly_payment_min_input = QLineEdit()
        self.monthly_payment_max_input = QLineEdit()

        for widget in (
            self.monthly_payment_min_input,
            self.monthly_payment_max_input,
        ):
            widget.setValidator(
                QIntValidator(1, 2_000_000_000, self)
            )

        self.monthly_payment_min_input.setPlaceholderText(
            "No minimum"
        )
        self.monthly_payment_max_input.setPlaceholderText(
            "No maximum"
        )

        payment_form.addRow(
            "Minimum monthly payment ($):",
            self.monthly_payment_min_input,
        )
        payment_form.addRow(
            "Maximum monthly payment ($):",
            self.monthly_payment_max_input,
        )
        layout.addWidget(payment_group)

        # F02 — Beds and baths
        beds_group = QGroupBox("Bedrooms and Bathrooms")
        beds_form = QFormLayout(beds_group)

        self.minimum_bedrooms_combo = QComboBox()
        self.minimum_bedrooms_combo.addItem("Any", None)
        for value in range(1, 6):
            self.minimum_bedrooms_combo.addItem(
                str(value), value
            )

        self.minimum_bathrooms_combo = QComboBox()
        self.minimum_bathrooms_combo.addItem("Any", None)
        for value in (1, 1.5, 2, 3, 4):
            self.minimum_bathrooms_combo.addItem(
                str(value), value
            )

        beds_form.addRow(
            "Minimum bedrooms:", self.minimum_bedrooms_combo
        )
        beds_form.addRow(
            "Minimum bathrooms:", self.minimum_bathrooms_combo
        )
        layout.addWidget(beds_group)

        # F03 — Listing type
        listing_type_group = QGroupBox("Listing Type")
        listing_type_layout = QVBoxLayout(
            listing_type_group
        )

        self.listing_type_controls = {}

        listing_types = (
            ("by_owner", "By owner", True),
            ("by_agent", "By agent", True),
            ("new_construction", "New construction", True),
            ("foreclosure", "Foreclosure", True),
            ("auction", "Auction", True),
            ("hidden_foreclosed", "Hidden foreclosed", False),
            ("pre_foreclosure", "Pre-foreclosure", False),
        )

        for key, label, default_checked in listing_types:
            checkbox = QCheckBox(label)
            checkbox.setChecked(default_checked)
            self.listing_type_controls[key] = checkbox
            listing_type_layout.addWidget(checkbox)

        layout.addWidget(listing_type_group)

        # F04 — Listing status
        status_group = QGroupBox("Listing Status")
        status_form = QFormLayout(status_group)

        self.listing_status_combo = QComboBox()
        self.listing_status_combo.addItem("Any", None)

        for label, value in (
            ("Active", "active"),
            ("Coming soon", "coming_soon"),
            ("Zillow preview", "zillow_preview"),
            (
                "Accepting backup offers",
                "accepting_backup_offers",
            ),
            (
                "Pending / under contract",
                "pending_under_contract",
            ),
        ):
            self.listing_status_combo.addItem(
                label, value
            )

        status_form.addRow(
            "Status:", self.listing_status_combo
        )
        layout.addWidget(status_group)

        # F05 — Tours
        tours_group = QGroupBox("Tours")
        tours_layout = QVBoxLayout(tours_group)

        self.open_house_checkbox = self._make_tri_checkbox(
            "Open house"
        )
        self.tour_3d_checkbox = self._make_tri_checkbox(
            "3D tour"
        )
        self.showcase_checkbox = self._make_tri_checkbox(
            "Showcase"
        )

        for checkbox in (
            self.open_house_checkbox,
            self.tour_3d_checkbox,
            self.showcase_checkbox,
        ):
            tours_layout.addWidget(checkbox)

        layout.addWidget(tours_group)

        # F06 — Garage (independent of G6 parking spots)
        garage_group = QGroupBox("Garage")
        garage_layout = QVBoxLayout(garage_group)

        self.has_garage_checkbox = self._make_tri_checkbox(
            "Must have garage"
        )
        garage_layout.addWidget(self.has_garage_checkbox)
        layout.addWidget(garage_group)

        # F07 — Basement
        basement_group = QGroupBox("Basement")
        basement_layout = QVBoxLayout(basement_group)

        self.has_basement_checkbox = self._make_tri_checkbox(
            "Has basement"
        )
        self.finished_basement_checkbox = (
            self._make_tri_checkbox("Finished basement")
        )
        self.unfinished_basement_checkbox = (
            self._make_tri_checkbox("Unfinished basement")
        )

        for checkbox in (
            self.has_basement_checkbox,
            self.finished_basement_checkbox,
            self.unfinished_basement_checkbox,
        ):
            basement_layout.addWidget(checkbox)

        layout.addWidget(basement_group)

        # F08 — Single story
        story_group = QGroupBox("Stories")
        story_layout = QVBoxLayout(story_group)

        self.single_story_checkbox = self._make_tri_checkbox(
            "Single story only"
        )
        story_layout.addWidget(self.single_story_checkbox)
        layout.addWidget(story_group)

        # F09 — Senior 55+
        senior_group = QGroupBox("55+ Community")
        senior_form = QFormLayout(senior_group)

        self.senior_55_plus_combo = QComboBox()
        self.senior_55_plus_combo.addItem(
            "Include / Any", None
        )
        self.senior_55_plus_combo.addItem(
            "Only 55+ communities", "only"
        )

        senior_form.addRow(
            "55+ filter:", self.senior_55_plus_combo
        )
        layout.addWidget(senior_group)

        # F10 — Amenities
        amenities_group = QGroupBox("Popular Amenities")
        amenities_layout = QVBoxLayout(amenities_group)

        self.amenity_ac_checkbox = self._make_tri_checkbox(
            "Air conditioning"
        )
        self.amenity_pool_checkbox = self._make_tri_checkbox(
            "Swimming pool"
        )
        self.amenity_waterfront_checkbox = (
            self._make_tri_checkbox("Waterfront")
        )

        for checkbox in (
            self.amenity_ac_checkbox,
            self.amenity_pool_checkbox,
            self.amenity_waterfront_checkbox,
        ):
            amenities_layout.addWidget(checkbox)

        layout.addWidget(amenities_group)

        # F11 — Views
        views_group = QGroupBox("Views")
        views_layout = QVBoxLayout(views_group)

        self.view_city_checkbox = self._make_tri_checkbox(
            "City view"
        )
        self.view_mountain_checkbox = (
            self._make_tri_checkbox("Mountain view")
        )
        self.view_park_checkbox = self._make_tri_checkbox(
            "Park view"
        )
        self.view_water_checkbox = self._make_tri_checkbox(
            "Water view"
        )

        for checkbox in (
            self.view_city_checkbox,
            self.view_mountain_checkbox,
            self.view_park_checkbox,
            self.view_water_checkbox,
        ):
            views_layout.addWidget(checkbox)

        layout.addWidget(views_group)

        # F12 — Commute
        commute_group = QGroupBox("Commute")
        commute_form = QFormLayout(commute_group)

        self.commute_destination_input = QLineEdit()
        self.commute_destination_input.setPlaceholderText(
            "Destination name"
        )

        self.commute_latitude_input = QLineEdit()
        self.commute_latitude_input.setPlaceholderText(
            "Latitude"
        )

        self.commute_longitude_input = QLineEdit()
        self.commute_longitude_input.setPlaceholderText(
            "Longitude"
        )

        self.commute_latitude_input.setValidator(
            QDoubleValidator(-90.0, 90.0, 8, self)
        )
        self.commute_longitude_input.setValidator(
            QDoubleValidator(-180.0, 180.0, 8, self)
        )

        self.clear_commute_destination_button = QPushButton(
            "Clear destination"
        )

        self.commute_mode_combo = QComboBox()
        self.commute_mode_combo.addItem(
            "Driving", "driving"
        )
        self.commute_mode_combo.addItem(
            "Transit", "transit"
        )
        self.commute_mode_combo.addItem(
            "Walking", "walking"
        )
        self.commute_mode_combo.addItem(
            "Biking", "biking"
        )

        self.commute_time_combo = QComboBox()
        self.commute_time_combo.addItem("Now", "now")
        self.commute_time_combo.addItem(
            "Rush hour", "rushHour"
        )
        self.commute_time_combo.addItem(
            "Off peak", "offPeak"
        )

        self.commute_max_minutes_combo = QComboBox()
        self.commute_max_minutes_combo.addItem(
            "Any", None
        )
        for value in (15, 30, 45, 60):
            self.commute_max_minutes_combo.addItem(
                f"{value} minutes", value
            )

        commute_form.addRow(
            "Destination:", self.commute_destination_input
        )
        commute_form.addRow(
            "Latitude:", self.commute_latitude_input
        )
        commute_form.addRow(
            "Longitude:", self.commute_longitude_input
        )
        commute_form.addRow(
            "", self.clear_commute_destination_button
        )
        commute_form.addRow(
            "Travel mode:", self.commute_mode_combo
        )
        commute_form.addRow(
            "Time:", self.commute_time_combo
        )
        commute_form.addRow(
            "Maximum duration:",
            self.commute_max_minutes_combo,
        )

        layout.addWidget(commute_group)

        # F13 — Price reduction
        reduction_group = QGroupBox("Price Reduction")
        reduction_layout = QVBoxLayout(reduction_group)

        self.price_reduction_checkbox = (
            self._make_tri_checkbox(
                "Only price-reduced listings"
            )
        )
        reduction_layout.addWidget(
            self.price_reduction_checkbox
        )
        layout.addWidget(reduction_group)

        filters_layout.addWidget(group)

    def _activate_g8(self, *args):
        if not self._loading_g8_profile:
            self._g8_active = True

    @staticmethod
    def _tri_checkbox_value(checkbox):
        state = checkbox.checkState()

        if state == Qt.CheckState.PartiallyChecked:
            return None

        return state == Qt.CheckState.Checked

    @staticmethod
    def _set_tri_checkbox(checkbox, value):
        if value is None:
            checkbox.setCheckState(
                Qt.CheckState.PartiallyChecked
            )
        elif isinstance(value, bool):
            checkbox.setCheckState(
                Qt.CheckState.Checked
                if value
                else Qt.CheckState.Unchecked
            )
        else:
            raise ValueError(
                "Tri-state filter values must be boolean or None."
            )

    def _connect_g8_activation_signals(self):
        for checkbox in (
            *self.listing_type_controls.values(),
            self.open_house_checkbox,
            self.tour_3d_checkbox,
            self.showcase_checkbox,
            self.has_garage_checkbox,
            self.has_basement_checkbox,
            self.finished_basement_checkbox,
            self.unfinished_basement_checkbox,
            self.single_story_checkbox,
            self.amenity_ac_checkbox,
            self.amenity_pool_checkbox,
            self.amenity_waterfront_checkbox,
            self.view_city_checkbox,
            self.view_mountain_checkbox,
            self.view_park_checkbox,
            self.view_water_checkbox,
            self.price_reduction_checkbox,
        ):
            checkbox.stateChanged.connect(
                self._activate_g8
            )

        for widget in (
            self.monthly_payment_min_input,
            self.monthly_payment_max_input,
            self.commute_destination_input,
            self.commute_latitude_input,
            self.commute_longitude_input,
        ):
            widget.textEdited.connect(
                self._activate_g8
            )

        for combo in (
            self.minimum_bedrooms_combo,
            self.minimum_bathrooms_combo,
            self.listing_status_combo,
            self.senior_55_plus_combo,
            self.commute_mode_combo,
            self.commute_time_combo,
            self.commute_max_minutes_combo,
        ):
            combo.currentIndexChanged.connect(
                self._activate_g8
            )

        self.clear_commute_destination_button.clicked.connect(
            self._clear_commute_destination
        )

    def _clear_commute_destination(self):
        self.commute_destination_input.clear()
        self.commute_latitude_input.clear()
        self.commute_longitude_input.clear()
        self._activate_g8()
