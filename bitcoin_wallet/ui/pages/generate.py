"""Generates a new wallet and saves it to the wallets/ folder."""

from PyQt5.QtCore import Qt

from ...services import wallet
from .. import widgets
from ..worker import error_text
from .base import Page


class GeneratePage(Page):
    def __init__(self, app):
        super().__init__(app)
        self.header.addStretch()

        self.body.addWidget(widgets.button('Generate', self.generate, size=12, width=181, height=45),
                            alignment=Qt.AlignHCenter)
        self.body.addWidget(widgets.button('Back', lambda: app.go('home'), size=12, width=181, height=45),
                            alignment=Qt.AlignHCenter)
        self.body.addStretch()

        self.result = widgets.label(center=True)
        self.result.setWordWrap(True)
        self.result.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.body.addWidget(self.result)

    def on_enter(self, **kwargs):
        self.result.clear()

    def generate(self):
        try:
            new = wallet.generate_wallet()  # local only, fast
        except OSError as error:
            self.result.setText(error_text(error))
            return
        self.result.setText(f'Your new wallet is saved to {new.file}\n'
                            f'Address: {new.segwit_address}')
