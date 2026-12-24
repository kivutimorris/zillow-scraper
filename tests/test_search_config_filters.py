import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from app.views.search_config_view import SearchConfigView


@pytest.fixture(scope="module")
def app():
    instance = QApplication.instance() or QApplication([])
    yield instance


def make_view(app, monkeypatch, tmp_path):
    from core.search_profile_manager import SearchProfileManager
    monkeypatch.setattr(SearchProfileManager, "__init__", lambda self: _init_manager(self, tmp_path))
    return SearchConfigView()


def _init_manager(manager, tmp_path):
    import copy
    manager.config_dir = tmp_path
    manager.profile_file = tmp_path / "profiles.json"
    manager.profiles = [manager._create_default_profile()]
    manager._save()


def test_lot_size_controls_are_allowlisted_combos(app, monkeypatch, tmp_path):
    view = make_view(app, monkeypatch, tmp_path)
    assert view.min_lot_size_combo.currentData() is None
    assert [view.min_lot_size_combo.itemData(i) for i in range(view.min_lot_size_combo.count())] == [None, 7500]
    assert [view.max_lot_size_combo.itemData(i) for i in range(view.max_lot_size_combo.count())] == [None, 10890]


def test_payload_has_top_level_price_and_property_type(app, monkeypatch, tmp_path):
    view = make_view(app, monkeypatch, tmp_path)
    view.min_price_input.setText("250000")
    view.property_type_combo.setCurrentText("Houses")
    payload = view._build_payload()
    assert payload["price"] == {"min": 250000}
    assert payload["property_type"] == "Houses"
    assert "price" not in payload["filters"]
    assert set(payload) == {"price", "property_type", "filters"}


def test_unselected_down_payment_is_omitted(app, monkeypatch, tmp_path):
    view = make_view(app, monkeypatch, tmp_path)
    assert "down_payment" not in view._build_payload()["filters"]


def test_cleared_previously_selected_down_payment_is_explicit_none(app, monkeypatch, tmp_path):
    view = make_view(app, monkeypatch, tmp_path)
    view._loaded_down_payment_present = True
    view._loaded_down_payment = 150000
    view.down_payment_input.setText("")
    assert view._build_payload()["filters"]["down_payment"] is None


def test_positive_and_zero_down_payment_are_preserved(app, monkeypatch, tmp_path):
    view = make_view(app, monkeypatch, tmp_path)
    view.down_payment_input.setText("25000")
    assert view._build_payload()["filters"]["down_payment"] == 25000
    view.down_payment_input.setText("0")
    assert view._build_payload()["filters"]["down_payment"] == 0


def test_invalid_year_range_is_rejected(app, monkeypatch, tmp_path):
    view = make_view(app, monkeypatch, tmp_path)
    view.min_year_built_input.setText("2020")
    view.max_year_built_input.setText("1990")
    with pytest.raises(ValueError):
        view._build_payload()


def test_invalid_square_feet_range_is_rejected(app, monkeypatch, tmp_path):
    view = make_view(app, monkeypatch, tmp_path)
    view.min_square_feet_combo.setCurrentIndex(
        view.min_square_feet_combo.findData(2500)
    )
    view.max_square_feet_combo.setCurrentIndex(
        view.max_square_feet_combo.findData(1000)
    )
    with pytest.raises(ValueError):
        view._build_payload()
