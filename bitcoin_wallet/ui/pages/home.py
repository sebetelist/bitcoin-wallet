"""Start screen: main menu plus login / registration buttons."""

from .. import widgets
from .base import Page


class HomePage(Page):
    def __init__(self, app):
        super().__init__(app)

        self.header.setSpacing(8)
        self.header.addWidget(widgets.button('I have a key', lambda: app.go('register_key'),
                                             width=112, height=30))
        self.header.addStretch()
        self.header.addWidget(widgets.button('Login', lambda: app.go('login'), width=112, height=30))
        self.header.addWidget(widgets.button('Registration', lambda: app.go('register'),
                                             width=112, height=30, role='ok'))

        box, layout = widgets.card(260, spacing=8)
        for text, page in (('Generate wallet', 'generate'), ('Check balance', 'balance'),
                           ('Send', 'send'), ('Transactions', 'history')):
            layout.addWidget(widgets.button(text, lambda _=False, p=page: app.go(p), size=11, height=40))
        layout.addSpacing(4)
        layout.addWidget(widgets.button('Exit', app.close, size=11, height=40))
        self.add_centered(box)
        self.body.addStretch()
