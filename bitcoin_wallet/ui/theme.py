"""Light and dark themes as one application-wide Qt stylesheet.

Switching the theme is a single setStyleSheet() call and applies to every
widget, including ones created later. `colors()` gives the active palette
for the few places that render HTML (transaction history).
"""

from ..config import asset

DARK = {
    'bg': '#1b1e24',
    'card': '#252932',
    'border': '#353a45',
    'border_strong': '#4a505d',
    'text': '#e6e8ec',
    'muted': '#9099a8',
    'button': '#2f3440',
    'button_border': '#424857',
    'disabled': '#5c6370',
    'hover': '#383e4b',
    'pressed': '#2a2e38',
    'input': '#1d2027',
    'accent': '#f7931a',
    'accent_hover': '#ffa53d',
    'accent_text': '#1b1e24',
    'accent_disabled': '#6b4f2f',
    'danger': '#e5484d',
    'danger_hover': '#f2555a',
    'error': '#ff6b6b',
    'error_bg': '#3a2326',
    'success': '#3fb950',
    'chevron': asset('chevron-dark.svg'),
}

LIGHT = {
    'bg': '#f3f4f6',
    'card': '#ffffff',
    'border': '#dfe2e7',
    'border_strong': '#c3c8d0',
    'text': '#1f2328',
    'muted': '#6b7280',
    'button': '#ffffff',
    'button_border': '#cfd4db',
    'disabled': '#b0b6bf',
    'hover': '#f1f3f5',
    'pressed': '#e7eaee',
    'input': '#ffffff',
    'accent': '#f7931a',
    'accent_hover': '#e5850c',
    'accent_text': '#ffffff',
    'accent_disabled': '#f5c58c',
    'danger': '#d93036',
    'danger_hover': '#c0282e',
    'error': '#d93036',
    'error_bg': '#fdeeee',
    'success': '#1a7f37',
    'chevron': asset('chevron-light.svg'),
}

_TEMPLATE = """
QMainWindow, QWidget#helpWindow, QDialog, QMessageBox {{ background: {bg}; }}
QLabel, QCheckBox {{ color: {text}; background: transparent; }}
QLabel#muted, QLabel#fieldLabel {{ color: {muted}; }}
QLabel#status {{ color: {error}; }}
QLabel#status[kind="info"] {{ color: {muted}; }}
QLabel#success {{ color: {success}; }}
QLabel#qr {{ background: white; border-radius: 6px; padding: 4px; }}

QFrame#card {{ background: {card}; border: 1px solid {border}; border-radius: 12px; }}

QMenuBar {{ background: {bg}; color: {text}; border-bottom: 1px solid {border}; }}
QMenuBar::item {{ padding: 4px 10px; background: transparent; }}
QMenuBar::item:selected {{ background: {hover}; border-radius: 4px; }}
QMenu {{ background: {card}; color: {text}; border: 1px solid {border}; padding: 4px; }}
QMenu::item {{ padding: 6px 24px 6px 8px; border-radius: 4px; }}
QMenu::item:selected {{ background: {hover}; }}
QMenu::item:disabled {{ color: {disabled}; }}
QMenu::item:disabled:selected {{ background: transparent; }}
QMenu::separator {{ height: 1px; background: {border}; margin: 4px 6px; }}

QPushButton {{
    background: {button}; color: {text};
    border: 1px solid {button_border}; border-radius: 6px; padding: 0 14px;
}}
QPushButton:hover {{ background: {hover}; border-color: {border_strong}; }}
QPushButton:pressed {{ background: {pressed}; }}
QPushButton:disabled {{ color: {disabled}; }}
QPushButton[role="ok"] {{
    background: {accent}; color: {accent_text}; border: 1px solid {accent};
}}
QPushButton[role="ok"]:hover {{ background: {accent_hover}; border-color: {accent_hover}; }}
QPushButton[role="ok"]:disabled {{ background: {accent_disabled}; border-color: {accent_disabled}; }}
QPushButton[role="cancel"] {{ background: {danger}; color: white; border: 1px solid {danger}; }}
QPushButton[role="cancel"]:hover {{ background: {danger_hover}; }}
QPushButton[role="link"] {{
    background: transparent; border: none; color: {muted}; padding: 2px 6px;
}}
QPushButton[role="link"]:hover {{ color: {accent}; }}
QPushButton[role="link"]:checked {{ color: {accent}; font-weight: 600; }}

QLineEdit, QTextEdit, QTextBrowser, QComboBox {{
    background: {input}; color: {text};
    border: 1px solid {border}; border-radius: 6px; padding: 5px 8px;
    selection-background-color: {accent}; selection-color: {accent_text};
}}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{ border-color: {accent}; }}
QLineEdit[error="true"] {{ background: {error_bg}; border-color: {error}; }}
QLineEdit[display="true"], QTextEdit[display="true"], QTextBrowser[display="true"] {{
    background: transparent; border: none; padding: 0;
}}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox::down-arrow {{ image: url("{chevron}"); width: 12px; height: 12px; }}
QComboBox QAbstractItemView {{
    background: {card}; color: {text}; border: 1px solid {border};
    padding: 4px; outline: none;
    selection-background-color: {hover}; selection-color: {text};
}}
QComboBox QAbstractItemView::item {{ min-height: 24px; padding: 0 6px; border-radius: 4px; }}

QCheckBox {{ spacing: 6px; }}
QCheckBox::indicator {{
    width: 16px; height: 16px; border-radius: 4px;
    border: 1px solid {border_strong}; background: {input};
}}
QCheckBox::indicator:checked {{ background: {accent}; border-color: {accent}; image: url("{check}"); }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {border_strong}; border-radius: 3px; min-height: 24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }}
QToolTip {{ background: {card}; color: {text}; border: 1px solid {border}; padding: 4px; }}
"""

_current = DARK


def stylesheet(dark: bool) -> str:
    global _current
    _current = DARK if dark else LIGHT
    values = dict(_current)
    for key in ('chevron',):
        values[key] = values[key].replace('\\', '/')
    values['check'] = asset('check.svg').replace('\\', '/')
    return _TEMPLATE.format(**values)


def colors() -> dict:
    return _current
