"""Check the balance of any private key."""

from PyQt5.QtWidgets import QStackedWidget

from .. import widgets
from ..key_prompt import KeyPrompt
from ..wallet_view import WalletView
from .base import Page


class BalancePage(Page):
    def __init__(self, app):
        super().__init__(app)
        self.header.addStretch()

        self.prompt = KeyPrompt('Enter the secret key to check the balance')
        self.prompt.accepted.connect(self._show_wallet)
        self.prompt.back.connect(lambda: app.go('home'))

        self.view = WalletView()
        self.view.actions.addWidget(widgets.button('Exit', lambda: app.go('home'), width=131, height=41))

        self.stack = QStackedWidget()
        self.stack.addWidget(self.prompt)
        self.stack.addWidget(self.view)
        self.body.addWidget(self.stack)

    def on_enter(self, **kwargs):
        self.stack.setCurrentWidget(self.prompt)
        self.prompt.reset()

    def _show_wallet(self, key):
        self.stack.setCurrentWidget(self.view)
        self.view.load(key)
