"""Common layout of every screen: header buttons, big title, content."""

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget


class Page(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app  # MainWindow: navigation, database, session

        root = QVBoxLayout(self)
        root.setContentsMargins(30, 12, 30, 16)
        root.setSpacing(6)

        self.header = QHBoxLayout()
        root.addLayout(self.header)

        title = QLabel('BitcoinWallet')
        title_font = QFont('Berlin Sans FB Demi', 54)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        root.addWidget(title)

        self.body = QVBoxLayout()
        self.body.setSpacing(8)
        root.addLayout(self.body, 1)

    def on_enter(self, **kwargs):
        """Called every time the page is shown; override to reset the form."""
