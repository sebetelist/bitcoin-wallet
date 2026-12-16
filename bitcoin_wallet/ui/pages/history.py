"""Transactions and unspent outputs of a wallet."""

from html import escape

from PyQt5.QtWidgets import QStackedWidget, QTextBrowser

from ...config import TX_EXPLORER_URL
from ...services import wallet
from .. import theme, widgets
from ..key_prompt import KeyPrompt
from ..worker import error_text, run_async
from .base import Page


def _short(txid: str) -> str:
    return f'{txid[:16]}…{txid[-8:]}'


class HistoryPage(Page):
    def __init__(self, app):
        super().__init__(app)
        self._request = 0
        self._back_to = 'home'
        self._history = None
        self._message = ''
        self.add_back(lambda: app.go(self._back_to))

        self.prompt = KeyPrompt('Transactions',
                                'Enter a private key to see its transactions and unspent outputs. '
                                'The key is not saved.')
        self.prompt.accepted.connect(self._load)

        box, layout = widgets.card(spacing=6)
        self.text = QTextBrowser()
        self.text.setProperty('display', True)
        self.text.setOpenExternalLinks(True)
        self.text.setFont(widgets.font())
        layout.addWidget(self.text)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.prompt)
        self.stack.addWidget(box)
        self.body.addWidget(self.stack)

    def on_enter(self, key=None, **kwargs):
        """`key` is given when a logged-in user opens the page."""
        self._back_to = 'account' if key else 'home'
        if key:
            self._load(key)
        else:
            self.stack.setCurrentWidget(self.prompt)
            self.prompt.reset()

    def on_theme_changed(self):
        self._render()

    def _load(self, key):
        self._request += 1
        request = self._request
        self.stack.setCurrentIndex(1)
        self._show(request, None, 'Loading transactions…')
        run_async(wallet.fetch_history, key,
                  on_done=lambda history: self._show(request, history),
                  on_error=lambda error: self._show(request, None, error_text(error)))

    def _show(self, request, history, message=''):
        if request != self._request:
            return
        self._history, self._message = history, message
        self._render()

    def _render(self):
        c = theme.colors()
        h = self._history
        if h is None:
            self.text.setHtml(f'<p style="color:{c["muted"]}">{escape(self._message)}</p>')
            return

        mono = "font-family:Consolas,monospace;"
        heading = f'margin:14px 0 6px 0; font-size:11pt; font-weight:600; color:{c["text"]};'
        muted = f'color:{c["muted"]};'
        parts = [
            f'<div style="{muted}">SegWit</div>'
            f'<div style="{mono}">{h.segwit_address}</div>'
            f'<div style="{muted} margin-top:4px;">Legacy</div>'
            f'<div style="{mono}">{h.legacy_address}</div>',
            f'<div style="{heading}">Transactions &nbsp;<span style="{muted}">{len(h.transactions)}</span></div>',
        ]
        if h.transactions:
            rows = ''.join(
                f'<tr><td style="padding:3px 0;">'
                f'<a href="{TX_EXPLORER_URL}{tx}" style="color:{c["accent"]}; text-decoration:none; {mono}">'
                f'{_short(tx)}</a></td></tr>'
                for tx in h.transactions)
            parts.append(f'<table cellspacing="0">{rows}</table>')
        else:
            parts.append(f'<div style="{muted}">No transactions yet. Send some testnet coins '
                         f'to one of the addresses above and they will show up here.</div>')

        parts.append(f'<div style="{heading}">Unspent outputs &nbsp;'
                     f'<span style="{muted}">{len(h.unspents)}</span></div>')
        if h.unspents:
            head = (f'<tr style="{muted}"><td style="padding:2px 18px 4px 0;">Amount, BTC</td>'
                    f'<td style="padding:2px 18px 4px 0;">Confirmations</td><td style="padding:2px 0 4px 0;">Transaction</td></tr>')
            rows = ''.join(
                f'<tr><td style="padding:3px 18px 3px 0; font-weight:600;">{amount}</td>'
                f'<td style="padding:3px 18px 3px 0;">{confirmations}</td>'
                f'<td style="padding:3px 0;"><a href="{TX_EXPLORER_URL}{txid}" style="color:{c["accent"]}; '
                f'text-decoration:none; {mono}">{_short(txid)}</a></td></tr>'
                for amount, confirmations, txid in h.unspents)
            parts.append(f'<table cellspacing="0">{head}{rows}</table>')
        else:
            parts.append(f'<div style="{muted}">Nothing to spend.</div>')

        self.text.setHtml(f'<div style="color:{c["text"]};">{"".join(parts)}</div>')
