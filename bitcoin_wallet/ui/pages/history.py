"""Transaction hashes and unspent outputs of a wallet."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QStackedWidget, QTextEdit, QVBoxLayout, QWidget

from ...services import wallet
from .. import widgets
from ..key_prompt import KeyPrompt
from ..worker import error_text, run_async
from .base import Page


class HistoryPage(Page):
    def __init__(self, app):
        super().__init__(app)
        self.header.addStretch()
        self._request = 0
        self._back_to = 'home'

        self.prompt = KeyPrompt('Enter the secret key to view the transactions')
        self.prompt.accepted.connect(self._load)
        self.prompt.back.connect(lambda: app.go('home'))

        result = QWidget()
        layout = QVBoxLayout(result)
        layout.setContentsMargins(0, 0, 0, 0)
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setFont(widgets.font())
        layout.addWidget(self.text)
        layout.addWidget(widgets.button('Exit', lambda: app.go(self._back_to), width=131, height=41),
                         alignment=Qt.AlignHCenter)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.prompt)
        self.stack.addWidget(result)
        self.body.addWidget(self.stack)

    def on_enter(self, key=None, **kwargs):
        """`key` is given when a logged-in user opens the page."""
        self._back_to = 'account' if key else 'home'
        if key:
            self._load(key)
        else:
            self.stack.setCurrentWidget(self.prompt)
            self.prompt.reset()

    def _load(self, key):
        self._request += 1
        request = self._request
        self.stack.setCurrentIndex(1)
        self.text.setPlainText('Loading…')
        run_async(wallet.fetch_history, key,
                  on_done=lambda text: self._show(request, text),
                  on_error=lambda error: self._show(request, error_text(error)))

    def _show(self, request, text):
        if request == self._request:
            self.text.setPlainText(text)
