"""The "enter your private key" step used by the Balance and Hashes pages."""

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QVBoxLayout, QWidget

from ..services.wallet import WalletError, load_key
from . import widgets


class KeyPrompt(QWidget):
    accepted = pyqtSignal(object)  # bit Key

    def __init__(self, title, hint):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        box, layout = widgets.card(460, spacing=10)
        layout.addWidget(widgets.label(title, 13, bold=True))
        layout.addWidget(widgets.muted_label(hint))

        self.key = widgets.line_edit(password=True)
        self.key.setPlaceholderText('Private key (WIF)')
        self.key.returnPressed.connect(self._submit)
        layout.addWidget(self.key)

        self.warning = widgets.warning_label()
        layout.addWidget(self.warning)
        layout.addWidget(widgets.button('Continue', self._submit, height=38, role='ok'))

        outer.addWidget(box, alignment=Qt.AlignHCenter)
        outer.addStretch()

    def reset(self):
        self.key.clear()
        self.warning.clear()
        widgets.set_error(self.key, False)
        self.key.setFocus()

    def _submit(self):
        if not self.key.text().strip():
            widgets.set_error(self.key)
            self.warning.setText('This field cannot be left blank')
            return
        try:
            key = load_key(self.key.text())
        except WalletError as error:
            widgets.set_error(self.key)
            self.warning.setText(str(error))
            return
        self.key.clear()
        self.accepted.emit(key)
