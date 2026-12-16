"""Registration form. With `with_key=True` it is the "I have a key" form,
which creates the account for an existing private key."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QCheckBox, QFormLayout, QHBoxLayout, QLineEdit, QStackedWidget, QVBoxLayout, QWidget

from ...security.passphrase import generate_passphrase
from ...services import auth
from ...services.wallet import WalletError, load_key
from .. import widgets
from ..worker import error_text, run_async
from .base import Page


class RegisterPage(Page):
    def __init__(self, app, with_key=False):
        super().__init__(app)
        self.with_key = with_key

        self.header.addStretch()
        self.back_btn = widgets.button('Back', lambda: app.go('home'))
        self.header.addWidget(self.back_btn)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_form())
        self.stack.addWidget(self._build_success())
        self.body.addWidget(self.stack)

    def _build_form(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)

        form = QFormLayout()
        form.setFormAlignment(Qt.AlignHCenter)
        self.key = widgets.line_edit(password=True)
        self.email = widgets.line_edit()
        self.password = widgets.line_edit(password=True, read_only=True)
        self.password.setPlaceholderText('Press "Generate"')
        for field in (self.key, self.email):
            field.setFixedWidth(300)
        self.password.setFixedWidth(220)

        if self.with_key:
            form.addRow(widgets.label('Key', bold=True), self.key)
            self.key.editingFinished.connect(self._check_key)
        form.addRow(widgets.label('Email', bold=True), self.email)

        password_row = QHBoxLayout()
        password_row.addWidget(self.password)
        self.show_password = QCheckBox('Show')
        self.show_password.setFont(widgets.font())
        self.show_password.toggled.connect(
            lambda on: self.password.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password))
        password_row.addWidget(self.show_password)
        form.addRow(widgets.label('Password', bold=True), password_row)
        layout.addLayout(form)

        self.generate_btn = widgets.button('Generate', self.generate_password, width=161)
        layout.addWidget(self.generate_btn, alignment=Qt.AlignHCenter)

        self.warning = widgets.warning_label()
        layout.addWidget(self.warning)

        self.register_btn = widgets.button('Register now', self.register, width=161, height=45)
        layout.addWidget(self.register_btn, alignment=Qt.AlignHCenter)
        layout.addStretch()

        self.email.editingFinished.connect(self._check_email)
        return page

    def _build_success(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        message = widgets.label('You have successfully registered!', 16, center=True)
        message.setObjectName('success')
        layout.addWidget(message)
        layout.addWidget(widgets.button('OK', lambda: self.app.go('login'), size=14,
                                        width=101, role='ok'),
                         alignment=Qt.AlignHCenter)
        layout.addStretch()
        return page

    def on_enter(self, **kwargs):
        self.stack.setCurrentIndex(0)
        for field in (self.key, self.email, self.password):
            field.clear()
            widgets.set_error(field, False)
        self.show_password.setChecked(False)
        self.warning.clear()
        self.back_btn.show()

    # live validation (when a field loses focus)

    def _check_key(self):
        if not self.key.text().strip():
            return
        try:
            load_key(self.key.text())
            self.warning.clear()
        except WalletError as error:
            widgets.set_error(self.key)
            self.warning.setText(str(error))

    def _check_email(self):
        email = self.email.text().strip()
        if not email or self.stack.currentIndex() != 0:
            return
        if not auth.is_valid_email(email):
            widgets.set_error(self.email)
            self.warning.setText('This value is not a valid email address')
        elif self.app.db.user_exists(email):
            widgets.set_error(self.email)
            self.warning.setText('An account with that email already exists')
        else:
            self.warning.clear()

    # actions

    def generate_password(self):
        self.generate_btn.setEnabled(False)
        run_async(generate_passphrase,
                  on_done=self._on_password,
                  on_error=lambda e: (self.generate_btn.setEnabled(True),
                                      self.warning.setText(error_text(e))))

    def _on_password(self, password):
        self.generate_btn.setEnabled(True)
        self.password.setText(password)
        self.warning.setText('Remember this password: it cannot be recovered')

    def register(self):
        key = self.key.text().strip() if self.with_key else ''
        email = self.email.text().strip()
        password = self.password.text()

        required = [(self.email, email), (self.password, password)]
        if self.with_key:
            required.insert(0, (self.key, key))
        empty = [field for field, value in required if not value]
        if empty:
            for field in empty:
                widgets.set_error(field)
            self.warning.setText('These fields cannot be left blank')
            return

        self.register_btn.setEnabled(False)
        self.warning.setText('Creating account…')
        run_async(auth.register, self.app.db, email, password, key,
                  on_done=self._on_registered, on_error=self._on_error)

    def _on_registered(self, _result):
        self.register_btn.setEnabled(True)
        self.password.clear()
        self.key.clear()
        self.back_btn.hide()
        self.stack.setCurrentIndex(1)

    def _on_error(self, error):
        self.register_btn.setEnabled(True)
        self.warning.setText(error_text(error))
