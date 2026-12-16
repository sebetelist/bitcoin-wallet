"""Start screen: main menu plus login / registration buttons."""

from PyQt5.QtCore import Qt

from .. import widgets
from .base import Page


class HomePage(Page):
    def __init__(self, app):
        super().__init__(app)

        self.header.addWidget(widgets.button('I have a key', lambda: app.go('register_key')))
        self.header.addStretch()
        self.header.addWidget(widgets.button('Login', lambda: app.go('login')))
        self.header.addWidget(widgets.button('Registration', lambda: app.go('register')))

        for text, page in (('Generate', 'generate'), ('Balance', 'balance'),
                           ('Send', 'send'), ('Hashes', 'history')):
            self.body.addWidget(
                widgets.button(text, lambda _=False, p=page: app.go(p), size=12, width=181, height=45),
                alignment=Qt.AlignHCenter)
        self.body.addWidget(widgets.button('Exit', app.close, size=12, width=181, height=45),
                            alignment=Qt.AlignHCenter)
        self.body.addStretch()
