"""Login form."""

from ...services import auth
from ...services.wallet import load_key
from .. import widgets
from ..worker import error_text, run_async
from .base import Page


class LoginPage(Page):
    def __init__(self, app):
        super().__init__(app)

        self.add_back(lambda: app.go('home'))

        box, form = widgets.form_box(380)
        self.email = widgets.line_edit()
        self.password = widgets.line_edit(password=True)
        form.addRow(widgets.field_label('Email'), self.email)
        form.addRow(widgets.field_label('Password'), self.password)

        self.warning = widgets.warning_label()
        form.addRow(self.warning)

        self.login_btn = widgets.button('Login', self.login, height=40, role='ok')
        form.addRow('', self.login_btn)
        self.add_centered(box)
        self.body.addStretch()

        self.email.returnPressed.connect(self.password.setFocus)
        self.password.returnPressed.connect(self.login)

    def on_enter(self, **kwargs):
        self.password.clear()
        self.warning.clear()
        self.email.setFocus()

    def login(self):
        email = self.email.text().strip()
        password = self.password.text()
        for field, value in ((self.email, email), (self.password, password)):
            if not value:
                widgets.set_error(field)
                self.warning.setText('This field cannot be left blank')
                return

        self.login_btn.setEnabled(False)
        self.warning.info('Checking…')
        run_async(auth.login, self.app.db, email, password,
                  on_done=lambda wif: self._on_success(email, wif),
                  on_error=self._on_error)

    def _on_success(self, email, wif):
        self.login_btn.setEnabled(True)
        self.password.clear()
        self.app.start_session(email, load_key(wif))

    def _on_error(self, error):
        self.login_btn.setEnabled(True)
        self.password.clear()
        widgets.set_error(self.password)
        self.warning.setText(error_text(error))
