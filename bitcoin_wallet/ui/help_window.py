"""Settings → Help window."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QTextBrowser, QVBoxLayout, QWidget

from . import widgets

HELP_HTML = """
<h3 align="center">What is a private key?</h3>
<p align="justify">A private key is a secret alphanumeric number used to check balance
or send bitcoins to another address. The private key resembles a password,
no one should have access to it.</p>

<h3 align="center">What is a public key?</h3>
<p align="justify">The public key or the public address is generated from the private key
using cryptographic functions, but it is impossible to obtain the private key knowing
only the public one. Public addresses are used to receive bitcoins.</p>

<h3 align="center">What is a transaction hash?</h3>
<p align="justify">Also known as Transaction ID (TxID). Consists of alphanumeric characters
and represents the unique identification number of the transaction.</p>

<h3 align="center">What is a SegWit address?</h3>
<p align="justify">SegWit address allows bitcoin to process more transactions at the same
time. It does this by reducing the weight of a transaction on the blockchain. Higher
transaction speed means lower transaction fees.</p>
"""


class HelpWindow(QWidget):
    def __init__(self, parent):
        super().__init__(parent, Qt.Window)
        self.setObjectName('helpWindow')
        self.setWindowTitle('Help')
        self.setFixedSize(620, 500)

        layout = QVBoxLayout(self)
        text = QTextBrowser()
        text.setFont(widgets.font(10))
        text.setProperty('display', True)
        text.setHtml(HELP_HTML)
        layout.addWidget(text)
        layout.addWidget(widgets.button('OK', self.close, size=10, width=111),
                         alignment=Qt.AlignHCenter)
