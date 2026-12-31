import copy
import json
import uuid
from pathlib import Path


class SearchProfileManager:

    DEFAULT_SETTINGS = {
        "property_type": "Any",
        "filters": {},
        "extraction_fields": [],
        "export_format": "xlsx",
    }

    def __init__(self):
        project_root = Path(__file__).resolve().parent.parent

        self.config_dir = project_root / "config"
        self.profile_file = self.config_dir / "search_profiles.json"

        self.config_dir.mkdir(parents=True, exist_ok=True)

        self.profiles = self._load()

    def _create_default_profile(self):
        return {
            "id": str(uuid.uuid4()),
            "name": "Default Search",
            "settings": copy.deepcopy(self.DEFAULT_SETTINGS),
        }

    def _load(self):
        if not self.profile_file.exists():
            profiles = [self._create_default_profile()]
            self._save(profiles)
            return profiles

        try:
            with self.profile_file.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list) or not data:
                raise ValueError("Invalid profile data")

            valid_profiles = []

            for profile in data:
                if not isinstance(profile, dict):
                    continue

                if not profile.get("id") or not profile.get("name"):
                    continue

                settings = profile.get("settings", {})

                if not isinstance(settings, dict):
                    settings = {}

                merged_settings = copy.deepcopy(self.DEFAULT_SETTINGS)
                merged_settings.update(settings)

                merged_settings["property_type"] = (
                    self.normalize_property_type(
                        merged_settings.get("property_type")
                    )
                )

                valid_profiles.append({
                    "id": str(profile["id"]),
                    "name": str(profile["name"]),
                    "settings": merged_settings,
                })

            if not valid_profiles:
                raise ValueError("No valid profiles found")

            return valid_profiles

        except (OSError, json.JSONDecodeError, ValueError):
            profiles = [self._create_default_profile()]
            self._save(profiles)
            return profiles

    def _save(self, profiles=None):
        profiles = profiles if profiles is not None else self.profiles

        temp_file = self.profile_file.with_suffix(".tmp")

        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(profiles, file, indent=4)

        temp_file.replace(self.profile_file)

    def get_all(self):
        return copy.deepcopy(self.profiles)

    def get(self, profile_id):
        for profile in self.profiles:
            if profile["id"] == profile_id:
                return copy.deepcopy(profile)

        return None

    def create(self, name):
        name = name.strip()

        if not name:
            raise ValueError("Profile name cannot be empty")

        if any(p["name"].casefold() == name.casefold()
               for p in self.profiles):
            raise ValueError("A profile with this name already exists")

        profile = {
            "id": str(uuid.uuid4()),
            "name": name,
            "settings": copy.deepcopy(self.DEFAULT_SETTINGS),
        }

        self.profiles.append(profile)
        self._save()

        return copy.deepcopy(profile)

    def update(self, profile_id, name, settings):
        name = name.strip()

        if not name:
            raise ValueError("Profile name cannot be empty")

        for profile in self.profiles:
            if (
                profile["id"] != profile_id
                and profile["name"].casefold() == name.casefold()
            ):
                raise ValueError("A profile with this name already exists")

        for profile in self.profiles:
            if profile["id"] == profile_id:
                profile["name"] = name
                updated_settings = copy.deepcopy(settings)

                if not isinstance(updated_settings, dict):
                    raise ValueError("Invalid profile settings")

                updated_settings["property_type"] = (
                    self.normalize_property_type(
                        updated_settings.get("property_type")
                    )
                )

                profile["settings"] = updated_settings
                self._save()
                return copy.deepcopy(profile)

        raise ValueError("Profile not found")

    def duplicate(self, profile_id, new_name):
        original = self.get(profile_id)

        if original is None:
            raise ValueError("Profile not found")

        new_profile = self.create(new_name)
        new_profile["settings"] = copy.deepcopy(original["settings"])

        return self.update(
            new_profile["id"],
            new_profile["name"],
            new_profile["settings"],
        )

    def rename(self, profile_id, new_name):
        profile = self.get(profile_id)

        if profile is None:
            raise ValueError("Profile not found")

        return self.update(
            profile_id,
            new_name,
            profile["settings"],
        )

    def delete(self, profile_id):
        if len(self.profiles) <= 1:
            raise ValueError("At least one search profile must remain")

        original_count = len(self.profiles)

        self.profiles = [
            profile for profile in self.profiles
            if profile["id"] != profile_id
        ]

        if len(self.profiles) == original_count:
            raise ValueError("Profile not found")

        self._save()

    PROPERTY_TYPES = [
        "Any",
        "Houses",
        "Townhomes",
        "Multi-family",
        "Condos/Co-ops",
        "Lots/Land",
        "Apartments",
        "Manufactured",
    ]

    LEGACY_PROPERTY_TYPES = {
        "Townhouses": "Townhomes",
        "Condos": "Condos/Co-ops",
        "Land": "Lots/Land",
    }

    @classmethod
    def normalize_property_type(cls, value):
        if not isinstance(value, str):
            return "Any"

        value = value.strip()

        value = cls.LEGACY_PROPERTY_TYPES.get(
            value,
            value,
        )

        if value not in cls.PROPERTY_TYPES:
            return "Any"

        return value