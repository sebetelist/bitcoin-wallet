"""The "enter your private key" step used by the Balance and Hashes pages."""

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QVBoxLayout, QWidget

from ..services.wallet import WalletError, load_key
from . import widgets


class KeyPrompt(QWidget):
    accepted = pyqtSignal(object)  # bit Key
    back = pyqtSignal()

    def __init__(self, hint):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(widgets.label(hint, center=True))

        self.key = widgets.line_edit(password=True)
        self.key.setMinimumHeight(40)
        self.key.returnPressed.connect(self._submit)
        layout.addWidget(self.key)

        self.warning = widgets.warning_label()
        layout.addWidget(self.warning)

        buttons = widgets.button('OK', self._submit, width=131, height=41)
        layout.addWidget(buttons, alignment=Qt.AlignHCenter)
        layout.addWidget(widgets.button('Back', self.back.emit, width=131, height=41),
                         alignment=Qt.AlignHCenter)
        layout.addStretch()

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
