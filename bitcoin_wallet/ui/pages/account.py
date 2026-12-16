"""Logged-in user's wallet."""

from .. import widgets
from ..wallet_view import WalletView
from .base import Page


class AccountPage(Page):
    def __init__(self, app):
        super().__init__(app)

        self.user = widgets.label()
        self.header.addWidget(self.user)
        self.header.addStretch()
        self.header.addWidget(widgets.button('Log out', app.end_session))

        self.view = WalletView()
        self.view.actions.addWidget(widgets.button(
            'Send', lambda: app.go('send', key=app.session_key), width=171, height=45))
        self.view.actions.addWidget(widgets.button(
            'Hashes', lambda: app.go('history', key=app.session_key), width=171, height=45))
        self.body.addWidget(self.view)

    def on_enter(self, **kwargs):
        self.user.setText(self.app.session_email or '')
        self.view.load(self.app.session_key)
