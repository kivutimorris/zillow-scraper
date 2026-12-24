import json

import pytest

from core.search_profile_manager import SearchProfileManager


@pytest.fixture
def manager(tmp_path):
    instance = SearchProfileManager()

    instance.config_dir = tmp_path
    instance.profile_file = tmp_path / "search_profiles.json"

    instance.config_dir.mkdir(parents=True, exist_ok=True)

    instance.profiles = [
        instance._create_default_profile()
    ]

    instance._save()

    return instance


def test_default_property_type_is_any(manager):
    profile = manager.get_all()[0]

    assert profile["settings"]["property_type"] == "Any"


@pytest.mark.parametrize(
    "property_type",
    SearchProfileManager.PROPERTY_TYPES,
)
def test_all_supported_property_types_can_be_saved(
    manager,
    property_type,
):
    profile = manager.get_all()[0]

    settings = profile["settings"]
    settings["property_type"] = property_type

    updated = manager.update(
        profile["id"],
        profile["name"],
        settings,
    )

    assert updated["settings"]["property_type"] == property_type


@pytest.mark.parametrize(
    ("legacy", "expected"),
    [
        ("Townhouses", "Townhomes"),
        ("Condos", "Condos/Co-ops"),
        ("Land", "Lots/Land"),
    ],
)
def test_legacy_property_types_are_normalized(
    manager,
    legacy,
    expected,
):
    profile = manager.get_all()[0]

    settings = profile["settings"]
    settings["property_type"] = legacy

    updated = manager.update(
        profile["id"],
        profile["name"],
        settings,
    )

    assert updated["settings"]["property_type"] == expected


@pytest.mark.parametrize(
    "invalid",
    [
        None,
        "",
        "Unknown",
        123,
    ],
)
def test_invalid_property_type_defaults_to_any(
    manager,
    invalid,
):
    assert (
        manager.normalize_property_type(invalid)
        == "Any"
    )


def test_property_type_survives_profile_reload(manager):
    profile = manager.get_all()[0]

    settings = profile["settings"]
    settings["property_type"] = "Manufactured"

    manager.update(
        profile["id"],
        profile["name"],
        settings,
    )

    reloaded = SearchProfileManager()
    reloaded.config_dir = manager.config_dir
    reloaded.profile_file = manager.profile_file
    reloaded.profiles = reloaded._load()

    saved = reloaded.get(profile["id"])

    assert saved["settings"]["property_type"] == "Manufactured"


def test_property_type_change_preserves_price_filters(manager):
    profile = manager.get_all()[0]

    settings = profile["settings"]
    settings["property_type"] = "Apartments"
    settings["filters"] = {
        "price": {
            "min": 300000,
            "max": 500000,
        }
    }

    updated = manager.update(
        profile["id"],
        profile["name"],
        settings,
    )

    assert updated["settings"]["property_type"] == "Apartments"
    assert updated["settings"]["filters"]["price"] == {
        "min": 300000,
        "max": 500000,
    }


def test_property_types_are_loaded_from_existing_profile_file(
    tmp_path,
):
    profile_data = [
        {
            "id": "legacy-profile",
            "name": "Legacy Profile",
            "settings": {
                "property_type": "Condos",
            },
        }
    ]

    profile_file = tmp_path / "search_profiles.json"

    profile_file.write_text(
        json.dumps(profile_data),
        encoding="utf-8",
    )

    instance = SearchProfileManager()
    instance.config_dir = tmp_path
    instance.profile_file = profile_file
    instance.profiles = instance._load()

    profile = instance.get("legacy-profile")

    assert profile["settings"]["property_type"] == "Condos/Co-ops"
