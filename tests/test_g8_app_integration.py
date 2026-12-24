"""G8 application-integration tests for SearchConfigView.

These tests exercise the boundary between the G8 UI, persisted search-profile
settings, and the payload emitted to the search workflow. They deliberately do
not modify or replace the protected G6 regression tests.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app.views.search_config_view import SearchConfigView


@pytest.fixture(scope="module")
def app():
    instance = QApplication.instance() or QApplication([])
    yield instance


def _init_manager(manager, tmp_path):
    manager.config_dir = tmp_path
    manager.profile_file = tmp_path / "profiles.json"
    manager.profiles = [manager._create_default_profile()]
    manager._save()


def make_view(app, monkeypatch, tmp_path):
    from core.search_profile_manager import SearchProfileManager

    monkeypatch.setattr(
        SearchProfileManager,
        "__init__",
        lambda self: _init_manager(self, tmp_path),
    )
    return SearchConfigView()


def set_profile_filters(view, filters):
    """Persist filters through the profile manager, then reload the profile."""
    profile = view.profile_manager.get(view.current_profile_id)
    settings = dict(profile["settings"])
    settings["filters"] = filters
    updated = view.profile_manager.update(
        view.current_profile_id,
        profile["name"],
        settings,
    )
    view.refresh_profiles(updated["id"])


def set_tri_state(widget, value):
    state = {
        None: Qt.CheckState.PartiallyChecked,
        False: Qt.CheckState.Unchecked,
        True: Qt.CheckState.Checked,
    }[value]
    widget.setCheckState(state)


def test_legacy_profile_does_not_gain_sale_filters_without_g8_activation(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)

    payload = view._build_payload()

    assert view._loaded_sale_filters_present is False
    assert view._g8_active is False
    assert "sale_filters" not in payload["filters"]


def test_g8_control_activation_adds_all_thirteen_sale_filter_sections(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)

    view.open_house_checkbox.setCheckState(Qt.CheckState.Checked)

    payload = view._build_payload()
    sale = payload["filters"]["sale_filters"]

    assert view._g8_active is True
    assert set(sale) == {
        "monthly_payment",
        "beds_baths",
        "listing_type",
        "listing_status",
        "tours",
        "parking",
        "basement",
        "single_story",
        "senior_55_plus",
        "amenities",
        "views",
        "commute",
        "price_reduction",
    }
    assert sale["tours"]["open_house"] is True


def test_g8_payload_preserves_existing_g6_filters_and_top_level_price(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view.min_price_input.setText("250000")
    view.parking_spots_combo.setCurrentIndex(
        view.parking_spots_combo.findData(2)
    )
    view.has_garage_checkbox.setCheckState(Qt.CheckState.Checked)

    payload = view._build_payload()

    assert payload["price"] == {"min": 250000}
    assert payload["filters"]["parking_spots"] == 2
    assert payload["filters"]["sale_filters"]["parking"] == {
        "has_garage": True
    }


def test_monthly_payment_and_beds_baths_are_serialized_to_contract_keys(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view.monthly_payment_min_input.setText("1800")
    view.monthly_payment_max_input.setText("3200")
    view.minimum_bedrooms_combo.setCurrentIndex(
        view.minimum_bedrooms_combo.findData(3)
    )
    view.minimum_bathrooms_combo.setCurrentIndex(
        view.minimum_bathrooms_combo.findData(1.5)
    )
    view.open_house_checkbox.setCheckState(Qt.CheckState.Checked)

    sale = view._build_payload()["filters"]["sale_filters"]

    assert sale["monthly_payment"] == {
        "minimum": 1800,
        "maximum": 3200,
    }
    assert sale["beds_baths"] == {
        "minimum_bedrooms": 3,
        "minimum_bathrooms": 1.5,
    }


def test_listing_type_serialization_omits_default_true_and_false_options(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view.listing_type_controls["by_owner"].setChecked(False)
    view.listing_type_controls["hidden_foreclosed"].setChecked(True)
    view.open_house_checkbox.setCheckState(Qt.CheckState.Checked)

    selections = (
        view._build_payload()["filters"]["sale_filters"]["listing_type"]
        ["selections"]
    )

    assert selections == {
        "fsbo": {"value": False},
        "pmf": True,
    }


def test_listing_status_and_senior_mode_use_pipeline_compatible_scalars(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view._set_combo_data(
        view.listing_status_combo,
       "pending_under_contract",
    )

    view._set_combo_data(view.senior_55_plus_combo, "only")
    view.open_house_checkbox.setCheckState(Qt.CheckState.Checked)

    sale = view._build_payload()["filters"]["sale_filters"]

    #assert sale["listing_status"] == "pnd"
    assert sale["listing_status"] == "pending_under_contract"
    assert sale["senior_55_plus"] == "only"


def test_tri_state_sections_preserve_true_false_and_none_values(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    set_tri_state(view.open_house_checkbox, True)
    set_tri_state(view.tour_3d_checkbox, False)
    set_tri_state(view.showcase_checkbox, None)
    set_tri_state(view.has_garage_checkbox, False)
    set_tri_state(view.single_story_checkbox, True)
    set_tri_state(view.amenity_pool_checkbox, True)
    set_tri_state(view.view_water_checkbox, False)
    set_tri_state(view.price_reduction_checkbox, True)

    sale = view._build_payload()["filters"]["sale_filters"]

    assert sale["tours"] == {
        "open_house": True,
        "tour_3d": False,
        "showcase": None,
    }
    assert sale["parking"]["has_garage"] is False
    assert sale["single_story"]["single_story_only"] is True
    assert sale["amenities"]["pool"] is True
    assert sale["views"]["water"] is False
    assert sale["price_reduction"]["only_price_reduction"] is True


def test_basement_children_require_parent_selection(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    set_tri_state(view.finished_basement_checkbox, True)

    with pytest.raises(ValueError, match="Has basement"):
        view._build_payload()


def test_basement_parent_and_both_children_can_be_selected(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    set_tri_state(view.has_basement_checkbox, True)
    set_tri_state(view.finished_basement_checkbox, True)
    set_tri_state(view.unfinished_basement_checkbox, True)

    basement = (
        view._build_payload()["filters"]["sale_filters"]["basement"]
    )

    assert basement == {
        "has_basement": True,
        "finished": True,
        "unfinished": True,
    }


def test_commute_destination_coordinates_and_non_default_options_serialize(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view.commute_destination_input.setText("Denver Union Station")
    view.commute_latitude_input.setText("39.7527")
    view.commute_longitude_input.setText("-105.0002")
    view._set_combo_data(view.commute_mode_combo, "transit")
    view._set_combo_data(view.commute_time_combo, "rushHour")
    view._set_combo_data(view.commute_max_minutes_combo, 30)
    view.open_house_checkbox.setCheckState(Qt.CheckState.Checked)

    commute = (
        view._build_payload()["filters"]["sale_filters"]["commute"]
    )

    assert commute == {
        "destination": {
            "text": "Denver Union Station",
            "latitude": 39.7527,
            "longitude": -105.0002,
        },
        "mode": "transit",
        "time": "rushHour",
        "max_minutes": 30,
    }


def test_commute_default_options_are_omitted_when_destination_is_present(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view.commute_destination_input.setText("Denver")
    view.commute_latitude_input.setText("39.7392")
    view.commute_longitude_input.setText("-104.9903")
    view.open_house_checkbox.setCheckState(Qt.CheckState.Checked)

    commute = (
        view._build_payload()["filters"]["sale_filters"]["commute"]
    )

    assert commute == {
        "destination": {
            "text": "Denver",
            "latitude": 39.7392,
            "longitude": -104.9903,
        }
    }


@pytest.mark.parametrize(
    ("latitude", "longitude", "message"),
    [
        ("91", "-104", "latitude must be between"),
        ("39", "-181", "longitude must be between"),
        ("39", "", "both commute destination coordinates"),
        ("north", "-104", "valid numbers"),
    ],
)
def test_invalid_commute_coordinates_are_rejected(
    app, monkeypatch, tmp_path, latitude, longitude, message
):
    view = make_view(app, monkeypatch, tmp_path)
    view.commute_destination_input.setText("Denver")
    view.commute_latitude_input.setText(latitude)
    view.commute_longitude_input.setText(longitude)
    view._activate_g8()

    with pytest.raises(ValueError, match=message):
        view._build_payload()


def test_commute_options_require_a_destination(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view._set_combo_data(view.commute_mode_combo, "walking")

    with pytest.raises(ValueError, match="commute destination"):
        view._build_payload()


def test_monthly_payment_range_is_validated(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    view.monthly_payment_min_input.setText("3500")
    view.monthly_payment_max_input.setText("2500")
    view._activate_g8()

    with pytest.raises(ValueError, match="Maximum monthly payment"):
        view._build_payload()


def test_existing_sale_filter_profile_loads_and_round_trips(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    stored = {
        "monthly_payment": {"minimum": 2100, "maximum": 4100},
        "beds_baths": {
            "minimum_bedrooms": 2,
            "minimum_bathrooms": 1.5,
        },
        "listing_type": {"selections": {"fsbo": {"value": False}}},
        #"listing_status": "lscmsn",
        "listing_status": "coming_soon",
        "tours": {
            "open_house": True,
            "tour_3d": None,
            "showcase": False,
        },
        "parking": {"has_garage": True},
        "basement": {
            "has_basement": True,
            "finished": True,
            "unfinished": False,
        },
        "single_story": {"single_story_only": True},
        "senior_55_plus": "only",
        "amenities": {"ac": True, "pool": False, "waterfront": None},
        "views": {
            "city": True,
            "mountain": False,
            "park": None,
            "water": True,
        },
        "commute": {
            "destination": {
                "text": "Denver",
                "latitude": 39.7392,
                "longitude": -104.9903,
            },
            "mode": "walking",
            "time": "offPeak",
            "max_minutes": 45,
        },
        "price_reduction": {"only_price_reduction": True},
    }
    set_profile_filters(view, {"sale_filters": stored})

    view._activate_g8()

    payload = view._build_payload()

    assert view._loaded_sale_filters_present is True
    assert payload["filters"]["sale_filters"] == stored


def test_malformed_sale_filter_section_is_rejected_on_profile_load(
    app, monkeypatch, tmp_path
):
    view = make_view(app, monkeypatch, tmp_path)
    profile = view.profile_manager.get(view.current_profile_id)
    settings = dict(profile["settings"])
    settings["filters"] = {
        "sale_filters": {
            "monthly_payment": ["not", "a", "mapping"],
        }
    }
    view.profile_manager.update(
        view.current_profile_id,
        profile["name"],
        settings,
    )

    view.monthly_payment_min_input.setText("3500")
    view.monthly_payment_max_input.setText("2500")
    view._activate_g8()

    with pytest.raises(ValueError, match="Maximum monthly payment"):
        view._build_payload()

    with pytest.raises(ValueError, match="monthly_payment"):
        view.load_selected_profile()
