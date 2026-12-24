import json
from pathlib import Path


class ConfigManager:

    DEFAULT_SETTINGS = {
        "default_zillow_page": "search"
    }

    ZILLOW_PAGES = {
        "search": "https://www.zillow.com/homes",
        "buy": "https://www.zillow.com/homes/for_sale/",
        "rent": "https://www.zillow.com/moundville-mo/rentals/",
        "sell": "https://www.zillow.com/sell/"
    }

    def __init__(self):
        self.config_dir = Path(__file__).resolve().parent.parent / "config"
        self.config_file = self.config_dir / "settings.json"

        self.config_dir.mkdir(parents=True, exist_ok=True)

        self.settings = self._load()

    def _load(self):
        if not self.config_file.exists():
            self._save(self.DEFAULT_SETTINGS.copy())

        try:
            with self.config_file.open("r", encoding="utf-8") as file:
                settings = json.load(file)

            merged = self.DEFAULT_SETTINGS.copy()
            merged.update(settings)

            return merged

        except (json.JSONDecodeError, OSError):
            return self.DEFAULT_SETTINGS.copy()

    def _save(self, settings):
        with self.config_file.open("w", encoding="utf-8") as file:
            json.dump(settings, file, indent=4)

    @property
    def default_zillow_page(self):
        return self.settings.get("default_zillow_page", "search")

    @property
    def default_zillow_url(self):
        page = self.default_zillow_page
        return self.ZILLOW_PAGES.get(
            page,
            self.ZILLOW_PAGES["search"]
        )

    def set_default_zillow_page(self, page):
        if page not in self.ZILLOW_PAGES:
            raise ValueError(f"Unsupported Zillow page: {page}")

        self.settings["default_zillow_page"] = page
        self._save(self.settings)