"""Generates a new wallet and saves it to the wallets/ folder."""

import os

from PyQt5.QtCore import Qt

from ...services import wallet
from .. import widgets
from ..worker import error_text
from .base import Page


class GeneratePage(Page):
    def __init__(self, app):
        super().__init__(app)
        self.add_back(lambda: app.go('home'))

        box, layout = widgets.card(460, spacing=12)
        layout.addWidget(widgets.label('New wallet', 13, bold=True))
        layout.addWidget(widgets.muted_label(
            'Creates a new testnet key pair and saves the private key and QR codes '
            'to the wallets folder.'))
        layout.addWidget(widgets.button('Generate new wallet', self.generate, height=38, role='ok'))

        self.result_title = widgets.muted_label()
        self.result_address = widgets.label(mono=True)
        self.result_address.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.result_path = widgets.label(size=9, mono=True)
        self.result_path.setObjectName('muted')
        self.result_path.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.result_title)
        layout.addWidget(self.result_address)
        layout.addWidget(self.result_path)

        self.add_centered(box)
        self.body.addStretch()

    def on_enter(self, **kwargs):
        for w in (self.result_title, self.result_address, self.result_path):
            w.clear()
            w.hide()

    def generate(self):
        try:
            new = wallet.generate_wallet()  # local only, fast
        except OSError as error:
            self.result_title.setText(error_text(error))
            self.result_title.show()
            return
        self.result_title.setText('Your new address')
        self.result_address.setText(new.segwit_address)
        self.result_path.setText(f'Key and QR codes saved to\n{os.path.dirname(new.file)}')
        for w in (self.result_title, self.result_address, self.result_path):
            w.show()
