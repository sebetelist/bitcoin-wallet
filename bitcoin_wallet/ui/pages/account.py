"""Logged-in user's wallet."""

from .. import widgets
from ..wallet_view import WalletView
from .base import Page


class AccountPage(Page):
    def __init__(self, app):
        super().__init__(app)

        self.user = widgets.muted_label()
        self.user.setWordWrap(False)
        self.header.addWidget(self.user)
        self.header.addStretch()
        self.header.addWidget(widgets.button('Log out', app.end_session, width=112, height=30))

        self.view = WalletView()
        self.view.actions.addStretch()
        self.view.actions.addWidget(widgets.button(
            'Transactions', lambda: app.go('history', key=app.session_key), width=150, height=36))
        self.view.actions.addWidget(widgets.button(
            'Send', lambda: app.go('send', key=app.session_key), width=150, height=36, role='ok'))
        self.body.addWidget(self.view)

    def on_enter(self, **kwargs):
        self.user.setText('Signed in as ' + (self.app.session_email or ''))
        self.view.load(self.app.session_key)
