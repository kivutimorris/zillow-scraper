import sys

from PySide6.QtWidgets import QApplication
from app.main_window import MainWindow


def main():
    application = QApplication(sys.argv)

    application.setOrganizationName("PropertyDataStudio")
    application.setApplicationName("PropertyDataStudio")

    window = MainWindow()
    window.show()

    return application.exec()


if __name__ == "__main__":
    sys.exit(main())