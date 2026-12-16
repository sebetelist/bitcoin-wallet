"""Send bitcoins. Logged-in users don't type the sender key: the session key is used."""

from PyQt5.QtWidgets import QApplication, QComboBox, QListView, QMessageBox, QVBoxLayout, QWidget

from ...config import CURRENCIES
from ...services import market, wallet
from .. import widgets
from ..worker import error_text, run_async
from .base import Page

QR_SIZE = 110


class SendPage(Page):
    def __init__(self, app):
        super().__init__(app)
        self._session_key = None
        self._tx_link = ''
        self.add_back(self.cancel)

        box, self.form = widgets.form_box(440)
        self.sender = widgets.line_edit(password=True)
        self.recipient = widgets.line_edit()
        self.recipient.setPlaceholderText('testnet address')
        self.amount = widgets.line_edit()
        self.currency = QComboBox()
        self.currency.setView(QListView())  # lets the stylesheet style the items
        self.currency.setFont(widgets.font())
        self.currency.setMinimumHeight(32)
        self.currency.setFixedWidth(96)
        for code in CURRENCIES:
            self.currency.addItem('sat' if code == 'satoshi' else code.upper(), code)
        self.fee = widgets.line_edit()
        self.fee.setFixedWidth(90)

        self.sender.setPlaceholderText('Private key (WIF)')
        self.sender_label = widgets.field_label('Sender key')
        self.form.addRow(self.sender_label, self.sender)
        self.form.addRow(widgets.field_label('Recipient'), self.recipient)
        self.form.addRow(widgets.field_label('Amount'), widgets.row(self.amount, self.currency))
        self.form.addRow(widgets.field_label('Fee'),
                         widgets.row(self.fee, widgets.muted_label('sat/vB'), 1))

        self.warning = widgets.warning_label()
        self.form.addRow(self.warning)
        self.send_btn = widgets.button('Send', self.send, height=38, role='ok')
        self.form.addRow('', self.send_btn)

        # transaction QR, shown after a successful send
        self.result = QWidget()
        result_layout = QVBoxLayout(self.result)
        result_layout.setContentsMargins(0, 0, 0, 0)
        self.qr = widgets.qr_label(QR_SIZE)
        result_layout.addWidget(self.qr)
        result_layout.addWidget(widgets.button('Copy link', self.copy_link, height=28))
        result_layout.addStretch()

        self.body.addLayout(widgets.row(1, box, self.result, 1, spacing=16))
        self.body.addStretch()

    def on_enter(self, key=None, **kwargs):
        self._session_key = key
        self.sender.setVisible(key is None)
        self.sender_label.setVisible(key is None)
        for field in (self.sender, self.recipient, self.amount, self.fee):
            field.clear()
            widgets.set_error(field, False)
        self.warning.clear()
        self.result.hide()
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
            amount = wallet.parse_amount(self.amount.text())
        except wallet.WalletError as error:
            return self._fail(self.amount, str(error))
        try:
            fee = wallet.parse_fee(self.fee.text())
        except wallet.WalletError as error:
            return self._fail(self.fee, str(error))

        currency = self.currency.currentData()
        answer = QMessageBox.question(
            self, 'Confirm',
            f'Send {amount} {self.currency.currentText()} to\n{recipient}\nwith fee {fee} sat/vB?')
        if answer != QMessageBox.Yes:
            return

        self.send_btn.setEnabled(False)
        self.warning.info('Sending…')
        run_async(wallet.send, key, recipient, amount, currency, fee,
                  on_done=self._on_sent, on_error=self._on_error)

    def _on_sent(self, link):
        self.send_btn.setEnabled(True)
        self._tx_link = link
        self.warning.info('Sent! Scan the QR or copy the link to track it')
        self.qr.setPixmap(widgets.qr_pixmap(link, QR_SIZE))
        self.result.show()
        self.amount.clear()

    def _on_error(self, error):
        self.send_btn.setEnabled(True)
        self.warning.setText(error_text(error))

    def copy_link(self):
        QApplication.clipboard().setText(self._tx_link)
        self.warning.info('Link copied')
