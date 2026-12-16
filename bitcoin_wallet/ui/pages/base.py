"""Common layout of every screen: header buttons, title, content."""

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .. import widgets

HEADER_HEIGHT = 34


class Page(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app  # MainWindow: navigation, database, session

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 10, 24, 18)
        root.setSpacing(0)

        # same height on every page, even without buttons, so the title doesn't jump
        header_box = QWidget()
        header_box.setFixedHeight(HEADER_HEIGHT)
        self.header = QHBoxLayout(header_box)
        self.header.setContentsMargins(0, 0, 0, 0)
        root.addWidget(header_box)

        title = QLabel('BitcoinWallet')
        title_font = QFont()
        # Berlin Sans FB Demi comes with MS Office; Segoe UI Semibold otherwise
        title_font.setFamilies(['Berlin Sans FB Demi', 'Segoe UI Semibold'])
        title_font.setPointSize(40)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        root.addWidget(title)
        root.addSpacing(10)

        self.body = QVBoxLayout()
        self.body.setSpacing(10)
        root.addLayout(self.body, 1)

    def add_back(self, on_click):
        self.header.addStretch()
        self.header.addWidget(widgets.button('←  Back', on_click, width=112, height=30))

    def add_centered(self, widget):
        self.body.addWidget(widget, alignment=Qt.AlignHCenter)

    def on_enter(self, **kwargs):
        """Called every time the page is shown; override to reset the form."""

    def on_theme_changed(self):
        """Override if the page renders theme colours itself (HTML)."""
