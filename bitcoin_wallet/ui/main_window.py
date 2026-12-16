"""Main window: menu, theme, page navigation and the logged-in session.

Every screen is a page in a QStackedWidget, built once. The old code created
new widgets and connected new signals each time a screen opened, so handlers
piled up and fired on already closed widgets.
"""

from PyQt5.QtCore import QSettings
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QAction, QActionGroup, QApplication, QDesktopWidget, QMainWindow, QStackedWidget

from ..config import SETTINGS_PATH, WINDOW_SIZE, asset
from ..db import Database
from ..services import market
from .help_window import HelpWindow
from .pages.account import AccountPage
from .pages.balance import BalancePage
from .pages.generate import GeneratePage
from .pages.history import HistoryPage
from .pages.home import HomePage
from .pages.login import LoginPage
from .pages.register import RegisterPage
from .pages.send import SendPage
from .theme import stylesheet
from .worker import run_async


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('BitcoinWallet')
        self.setWindowIcon(QIcon(asset('i.png')))
        self.setFixedSize(*WINDOW_SIZE)

        self.db = Database()
        self.session_email = None
        self.session_key = None
        self.fee = None  # recommended fee, sat/vB
        self.help_window = None

        self._build_menu()

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.pages = {
            'home': HomePage(self),
            'login': LoginPage(self),
            'register': RegisterPage(self),
            'register_key': RegisterPage(self, with_key=True),
            'generate': GeneratePage(self),
            'balance': BalancePage(self),
            'send': SendPage(self),
            'history': HistoryPage(self),
            'account': AccountPage(self),
        }
        for page in self.pages.values():
            self.stack.addWidget(page)

        self._load_settings()
        self._center()
        run_async(market.fetch_fee, on_done=self._set_fee)

    # navigation

    def go(self, name, **kwargs):
        if name == 'account' and self.session_key is None:
            name = 'home'
        page = self.pages[name]
        self.stack.setCurrentWidget(page)
        page.on_enter(**kwargs)

    def start_session(self, email, key):
        self.session_email = email
        self.session_key = key
        self.go('account')

    def end_session(self):
        self.session_email = None
        self.session_key = None
        self.go('home')

    # menu, theme, settings

    def _build_menu(self):
        menu = self.menuBar().addMenu('Settings')
        self.action_dark = QAction(QIcon(asset('m.png')), 'Dark mode', self, checkable=True)
        self.action_light = QAction(QIcon(asset('s.png')), 'Light mode', self, checkable=True)
        group = QActionGroup(self)  # only one theme can be checked
        group.addAction(self.action_dark)
        group.addAction(self.action_light)
        self.action_dark.triggered.connect(lambda: self.set_theme(dark=True))
        self.action_light.triggered.connect(lambda: self.set_theme(dark=False))

        help_action = QAction(QIcon(asset('help.png')), 'Help', self)
        help_action.triggered.connect(self.show_help)

        menu.addAction(self.action_dark)
        menu.addAction(self.action_light)
        menu.addSeparator()
        menu.addAction(help_action)

    def set_theme(self, dark):
        (self.action_dark if dark else self.action_light).setChecked(True)
        QApplication.instance().setStyleSheet(stylesheet(dark))
        for page in getattr(self, 'pages', {}).values():
            page.on_theme_changed()

    def show_help(self):
        if self.help_window is None:
            self.help_window = HelpWindow(self)
        self.help_window.show()
        self.help_window.raise_()

    def _set_fee(self, fee):
        if fee is not None:
            self.fee = fee

    def _center(self):
        frame = self.frameGeometry()
        frame.moveCenter(QDesktopWidget().availableGeometry().center())
        self.move(frame.topLeft())

    def _load_settings(self):
        settings = QSettings(str(SETTINGS_PATH), QSettings.IniFormat)
        self.set_theme(dark=bool(int(settings.value('DarkTheme', 0))))
        self.go('home')

    def _save_settings(self):
        settings = QSettings(str(SETTINGS_PATH), QSettings.IniFormat)
        dark = self.action_dark.isChecked()
        settings.setValue('DarkTheme', int(dark))
        settings.setValue('LightTheme', int(not dark))

    def closeEvent(self, event):
        self._save_settings()
        self.db.close()
        super().closeEvent(event)
