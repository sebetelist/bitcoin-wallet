"""Check the balance of any private key."""

from PyQt5.QtWidgets import QStackedWidget

from ..key_prompt import KeyPrompt
from ..wallet_view import WalletView
from .base import Page


class BalancePage(Page):
    def __init__(self, app):
        super().__init__(app)
        self.add_back(lambda: app.go('home'))

        self.prompt = KeyPrompt('Check balance',
                                'Enter a private key to see its addresses and balance. '
                                'The key is not saved.')
        self.prompt.accepted.connect(self._show_wallet)
        self.view = WalletView()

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
