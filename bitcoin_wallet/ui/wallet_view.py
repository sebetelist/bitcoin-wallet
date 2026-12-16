"""Addresses, QR code, balance and BTC price of a wallet, on one card.

Shared by the Balance page and the logged-in account page.
"""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QButtonGroup, QHBoxLayout, QVBoxLayout, QWidget

from ..services import market, wallet
from . import widgets
from .worker import error_text, run_async

QR_SIZE = 116
_SECONDARY = (('satoshi', '{} sat'), ('usd', '$ {}'), ('eur', '€ {}'), ('rub', '₽ {}'))


class WalletView(QWidget):
    def __init__(self):
        super().__init__()
        self._request = 0
        self._qr = {}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        box, layout = widgets.card(spacing=6)
        outer.addWidget(box)
        outer.addStretch()

        top = QHBoxLayout()
        top.setSpacing(18)
        left = QVBoxLayout()
        left.setSpacing(2)

        self.segwit = widgets.line_edit(display=True, mono=True)
        self.legacy = widgets.line_edit(display=True, mono=True)
        left.addWidget(widgets.field_label('SegWit address'))
        left.addWidget(self.segwit)
        left.addSpacing(4)
        left.addWidget(widgets.field_label('Legacy address'))
        left.addWidget(self.legacy)
        left.addSpacing(10)

        left.addWidget(widgets.field_label('Balance'))
        self.balance_main = widgets.label('—', 18, bold=True)
        self.balance_main.setTextInteractionFlags(Qt.TextSelectableByMouse)
        left.addWidget(self.balance_main)
        self.balance_other = widgets.muted_label()
        left.addWidget(self.balance_other)
        left.addSpacing(6)

        self.price = widgets.label('—', bold=True)
        left.addLayout(widgets.row(widgets.muted_label('BTC price'), self.price,
                                   widgets.button('Refresh', self.refresh_price, height=26, role='link'),
                                   1, spacing=6))
        left.addStretch()
        top.addLayout(left, 1)

        right = QVBoxLayout()
        right.setSpacing(6)
        self.qr_label = widgets.qr_label(QR_SIZE)
        right.addWidget(self.qr_label)
        toggles = QButtonGroup(self)
        toggle_row = QHBoxLayout()
        for kind, text in (('segwit', 'SegWit'), ('legacy', 'Legacy')):
            btn = widgets.button(text, lambda _=False, k=kind: self._show_qr(k), height=24, role='link')
            btn.setCheckable(True)
            toggles.addButton(btn)
            toggle_row.addWidget(btn)
            if kind == 'segwit':
                self._segwit_toggle = btn
        right.addLayout(toggle_row)
        right.addStretch()
        top.addLayout(right)
        layout.addLayout(top)

        self.status = widgets.warning_label()
        layout.addWidget(self.status)

        # pages put their own buttons (Send, Transactions) here
        self.actions = QHBoxLayout()
        self.actions.setSpacing(8)
        layout.addLayout(self.actions)

    def load(self, key):
        """Shows `key`'s wallet; balance and price are fetched in the background."""
        self._request += 1
        request = self._request

        self.segwit.setText(key.segwit_address)
        self.legacy.setText(key.address)
        self.segwit.setCursorPosition(0)
        self.legacy.setCursorPosition(0)
        self._qr = {
            'segwit': widgets.qr_pixmap(key.segwit_address, QR_SIZE),
            'legacy': widgets.qr_pixmap(key.address, QR_SIZE),
        }
        self._segwit_toggle.setChecked(True)
        self._show_qr('segwit')

        self.balance_main.setText('…')
        self.balance_other.clear()
        self.status.info('Loading balance…')

        run_async(wallet.fetch_wallet_info, key,
                  on_done=lambda info: self._on_info(request, info),
                  on_error=lambda error: self._on_error(request, error))
        self.refresh_price()

    def _on_info(self, request, info):
        if request != self._request:  # the user already opened another wallet
            return
        self.status.clear()
        balances = info.balances
        self.balance_main.setText(f"{balances['btc']} BTC")
        self.balance_other.setText('   ·   '.join(fmt.format(balances[c]) for c, fmt in _SECONDARY))
        if info.pending:
            self.status.info(f'{info.pending:+} sat waiting for confirmation (already included)')

    def _on_error(self, request, error):
        if request == self._request:
            self.balance_main.setText('—')
            self.status.setText(error_text(error))

    def _show_qr(self, kind):
        if kind in self._qr:
            self.qr_label.setPixmap(self._qr[kind])

    def refresh_price(self):
        self.price.setText('…')
        run_async(market.fetch_price,
                  on_done=lambda price: self.price.setText(market.format_price(price)))
