import sys
from PySide6.QtWidgets import QApplication
from app.new_gui.main_window import MainWindow
from app.new_gui.theme import DARK_THEME

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Property Data Studio")
    app.setStyleSheet(DARK_THEME)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
