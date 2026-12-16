"""Send bitcoins. Logged-in users don't type the sender key: the session key is used."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QComboBox, QFormLayout, QHBoxLayout, QLabel, QMessageBox, QVBoxLayout

from ...config import CURRENCIES
from ...services import market, wallet
from .. import widgets
from ..worker import error_text, run_async
from .base import Page

QR_SIZE = 110


class SendPage(Page):
    def __init__(self, app):
        super().__init__(app)
        self.header.addStretch()
        self._session_key = None
        self._tx_link = ''

        self.form = QFormLayout()
        self.sender = widgets.line_edit(password=True)
        self.recipient = widgets.line_edit()
        self.currency = QComboBox()
        self.currency.setFont(widgets.font())
        self.currency.addItems(CURRENCIES)
        self.fee = widgets.line_edit()
        self.fee.setFixedWidth(80)
        self.amount = widgets.line_edit()
        self.amount.setFixedWidth(150)

        self.sender_label = widgets.label('Sender key', bold=True)
        self.form.addRow(self.sender_label, self.sender)
        self.form.addRow(widgets.label('Recipient', bold=True), self.recipient)
        currency_row = QHBoxLayout()
        currency_row.addWidget(self.currency)
        currency_row.addSpacing(20)
        currency_row.addWidget(widgets.label('Fee (sat/vB)', bold=True))
        currency_row.addWidget(self.fee)
        currency_row.addStretch()
        self.form.addRow(widgets.label('Currency', bold=True), currency_row)
        self.form.addRow(widgets.label('Amount', bold=True), self.amount)

        row = QHBoxLayout()
        left = QVBoxLayout()
        left.addLayout(self.form)
        self.warning = widgets.warning_label()
        left.addWidget(self.warning)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(widgets.button('Cancel', self.cancel, width=121, height=41, role='cancel'))
        self.send_btn = widgets.button('Send', self.send, width=121, height=41, role='ok')
        buttons.addWidget(self.send_btn)
        buttons.addStretch()
        left.addLayout(buttons)
        left.addStretch()
        row.addLayout(left, 1)

        right = QVBoxLayout()
        self.qr = QLabel()
        self.qr.setFixedSize(QR_SIZE, QR_SIZE)
        right.addWidget(self.qr)
        self.copy_btn = widgets.button('Copy link', self.copy_link, size=10)
        right.addWidget(self.copy_btn, alignment=Qt.AlignHCenter)
        right.addStretch()
        row.addLayout(right)
        self.body.addLayout(row)

    def on_enter(self, key=None, **kwargs):
        self._session_key = key
        self.sender.setVisible(key is None)
        self.sender_label.setVisible(key is None)
        for field in (self.sender, self.recipient, self.amount):
            field.clear()
            widgets.set_error(field, False)
        self.warning.clear()
        self.qr.clear()
        self.copy_btn.hide()
        self._tx_link = ''
        self.fee.setText(str(self.app.fee or ''))
        if self.app.fee is None:
            run_async(market.fetch_fee, on_done=self._on_fee)

    def _on_fee(self, fee):
        self.app.fee = fee
        if fee and not self.fee.text():
            self.fee.setText(str(fee))

    def cancel(self):
        self.app.go('account' if self._session_key else 'home')

    def _fail(self, field, message):
        if field is not None:
            widgets.set_error(field)
        self.warning.setText(message)

    def send(self):
        for field in (self.sender, self.recipient, self.fee, self.amount):
            widgets.set_error(field, False)
        try:
            key = self._session_key or wallet.load_key(self.sender.text())
        except wallet.WalletError as error:
            return self._fail(self.sender, str(error))

        recipient = self.recipient.text().strip()
        if not wallet.is_valid_address(recipient):
            return self._fail(self.recipient, 'Invalid testnet address')
        try:
            fee = wallet.parse_fee(self.fee.text())
        except wallet.WalletError as error:
            return self._fail(self.fee, str(error))
        try:
            amount = wallet.parse_amount(self.amount.text())
        except wallet.WalletError as error:
            return self._fail(self.amount, str(error))

        currency = self.currency.currentText()
        answer = QMessageBox.question(
            self, 'Confirm',
            f'Send {amount} {currency.upper()} to\n{recipient}\nwith fee {fee} sat/vB?')
        if answer != QMessageBox.Yes:
            return

        self.send_btn.setEnabled(False)
        self.warning.setText('Sending…')
        run_async(wallet.send, key, recipient, amount, currency, fee,
                  on_done=self._on_sent, on_error=self._on_error)

    def _on_sent(self, link):
        self.send_btn.setEnabled(True)
        self._tx_link = link
        self.warning.setText('Sent! Scan the QR or copy the link to track it')
        self.qr.setPixmap(widgets.qr_pixmap(link, QR_SIZE))
        self.copy_btn.show()
        self.amount.clear()

    def _on_error(self, error):
        self.send_btn.setEnabled(True)
        self.warning.setText(error_text(error))

    def copy_link(self):
        QApplication.clipboard().setText(self._tx_link)
        self.warning.setText('Link copied')
