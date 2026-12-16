import sys

from PyQt5.QtWidgets import QApplication

from .ui import widgets
from .ui.main_window import MainWindow


def setup_app(app: QApplication):
    app.setStyle('Fusion')
    app.setFont(widgets.font(10))  # menus, dialogs and message boxes too


def main():
    app = QApplication(sys.argv)
    setup_app(app)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
