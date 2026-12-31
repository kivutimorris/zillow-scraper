from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage

class BrowserProfile:

    def __init__(self, parent=None):
        app_data = Path(
            QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppDataLocation
            )
        )

        self.profile_path = app_data / "browser" / "zillow-profile"
        self.storage_path = self.profile_path / "storage"
        self.cache_path = self.profile_path / "cache"

        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.cache_path.mkdir(parents=True, exist_ok=True)

        # MainWindow should own this profile.
        self.profile = QWebEngineProfile("zillow-session", parent)

        self.profile.setPersistentStoragePath(str(self.storage_path))
        self.profile.setCachePath(str(self.cache_path))

        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies
        )

        self.profile.setHttpCacheType(
            QWebEngineProfile.HttpCacheType.DiskHttpCache
        )

    def create_page(self, parent=None):
        return QWebEnginePage(self.profile, parent)