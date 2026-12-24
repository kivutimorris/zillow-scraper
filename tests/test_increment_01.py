import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from app.main_window import MainWindow


class TestIncrement01(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = MainWindow()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.application.processEvents()

    def test_application_has_current_pages(self):
        expected = {
            "Home",
            "Router",
            "Property Search Configuration",
        }

        self.assertTrue(expected.issubset(self.window.pages.keys()))

    def test_home_to_router_navigation(self):
        self.window.home_view.router_button.click()

        self.assertEqual(
            self.window.current_page_name,
            "Router",
        )

    def test_router_to_property_search_configuration(self):
        self.window.show_page("Router")

        self.window.router_view.property_search_button.click()

        self.assertEqual(
            self.window.current_page_name,
            "Property Search Configuration",
        )

    def test_property_configuration_back_to_router(self):
        self.window.show_page("Property Search Configuration")

        self.window.search_config_view.back_button.click()

        self.assertEqual(
            self.window.current_page_name,
            "Router",
        )

    def test_router_back_to_home(self):
        self.window.show_page("Router")

        self.window.router_view.back_button.click()

        self.assertEqual(
            self.window.current_page_name,
            "Home",
        )


if __name__ == "__main__":
    unittest.main()
