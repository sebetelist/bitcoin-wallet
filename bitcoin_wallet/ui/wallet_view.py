"""Addresses, QR codes, balance and BTC price of a wallet.

Shared by the Balance page and the logged-in account page (the old code had
two copies of all these widgets).
"""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ..config import CURRENCIES
from ..services import market, wallet
from . import widgets
from .worker import error_text, run_async

QR_SIZE = 120
_CURRENCY_LABELS = {'btc': 'BTC', 'satoshi': 'Sat', 'usd': 'USD', 'eur': 'EUR', 'rub': 'RUB'}


class WalletView(QWidget):
    def __init__(self):
        super().__init__()
        self._request = 0
        self._qr = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        addresses = QGridLayout()
        self.segwit = widgets.line_edit(display=True)
        self.legacy = widgets.line_edit(display=True)
        addresses.addWidget(self.segwit, 0, 0)
        addresses.addWidget(widgets.button('SegWit QR', lambda: self._show_qr('segwit'), size=10), 0, 1)
        addresses.addWidget(self.legacy, 1, 0)
        addresses.addWidget(widgets.button('Legacy QR', lambda: self._show_qr('legacy'), size=10), 1, 1)
        root.addLayout(addresses)

        row = QHBoxLayout()
        balances = QGridLayout()
        balances.setVerticalSpacing(2)
        self.balance_values = {}
        for i, currency in enumerate(CURRENCIES):
            balances.addWidget(widgets.label(_CURRENCY_LABELS[currency], 12, bold=True), i, 0)
            value = widgets.label(size=12)
            value.setTextInteractionFlags(Qt.TextSelectableByMouse)
            balances.addWidget(value, i, 1)
            self.balance_values[currency] = value
        row.addLayout(balances)
        row.addStretch()

        # pages put their own buttons (Send, Hashes, Exit) here
        self.actions = QVBoxLayout()
        row.addLayout(self.actions)
        row.addStretch()

        self.qr_label = QLabel()
        self.qr_label.setFixedSize(QR_SIZE, QR_SIZE)
        row.addWidget(self.qr_label, alignment=Qt.AlignTop)
        root.addLayout(row)

        self.status = widgets.warning_label()
        root.addWidget(self.status)

        price_row = QHBoxLayout()
        self.price = widgets.label('$ N/A', 16, bold=True)
        price_row.addWidget(self.price)
        price_row.addWidget(widgets.button('Refresh', self.refresh_price, size=10))
        price_row.addStretch()
        root.addLayout(price_row)
        root.addStretch()

    def load(self, key):
        """Shows `key`'s wallet; balance and price are fetched in the background."""
        self._request += 1
        request = self._request

        self.segwit.setText('SegWit: ' + key.segwit_address)
        self.legacy.setText('Legacy: ' + key.address)
        self._qr = {
            'segwit': widgets.qr_pixmap(key.segwit_address, QR_SIZE),
            'legacy': widgets.qr_pixmap(key.address, QR_SIZE),
        }
        self._show_qr('segwit')

        for value in self.balance_values.values():
            value.setText('…')
        self.status.setText('Loading balance…')

        run_async(wallet.fetch_wallet_info, key,
                  on_done=lambda info: self._on_info(request, info),
                  on_error=lambda error: self._on_error(request, error))
        self.refresh_price()

    def _on_info(self, request, info):
        if request != self._request:  # the user already opened another wallet
            return
        self.status.clear()
        for currency, value in info.balances.items():
            self.balance_values[currency].setText(value)

    def _on_error(self, request, error):
        if request == self._request:
            self.status.setText(error_text(error))

    def _show_qr(self, kind):
        if kind in self._qr:
            self.qr_label.setPixmap(self._qr[kind])

    def refresh_price(self):
        run_async(market.fetch_price,
                  on_done=lambda price: self.price.setText(market.format_price(price)))
