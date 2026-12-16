"""Light and dark themes as one application-wide Qt stylesheet.

Replaces ~40 light_theme_* / dark_theme_* methods: switching the theme is a
single setStyleSheet() call and applies to every widget, including ones
created later.
"""

LIGHT = {
    'bg': 'white',
    'text': 'black',
    'button': 'rgb(238, 255, 251)',
    'button_hover': 'rgb(74, 255, 237)',
    'border': 'rgb(180, 200, 196)',
    'input_bg': 'white',
    'menu_selected': 'rgb(144, 200, 246)',
    'ok': 'rgb(142, 255, 146)',
    'ok_hover': 'rgb(56, 255, 72)',
    'ok_text': 'black',
    'cancel': 'rgb(255, 171, 171)',
    'cancel_hover': 'rgb(255, 112, 112)',
    'cancel_text': 'black',
}

DARK = {
    'bg': 'rgb(40, 44, 52)',
    'text': 'rgb(222, 225, 231)',
    'button': 'rgb(55, 60, 71)',
    'button_hover': 'rgb(117, 125, 147)',
    'border': 'rgb(75, 81, 94)',
    'input_bg': 'rgb(222, 225, 231)',
    'menu_selected': 'gray',
    'ok': 'rgb(0, 70, 0)',
    'ok_hover': 'rgb(0, 113, 0)',
    'ok_text': 'rgb(187, 193, 206)',
    'cancel': 'rgb(100, 0, 0)',
    'cancel_hover': 'rgb(140, 0, 0)',
    'cancel_text': 'rgb(187, 193, 206)',
}

_TEMPLATE = """
QMainWindow, QWidget#helpWindow {{ background: {bg}; }}
QLabel, QCheckBox {{ color: {text}; }}

QPushButton {{
    background-color: {button}; color: {text};
    border: 1px solid {border}; border-radius: 3px; padding: 4px 12px;
}}
QPushButton:hover {{ background-color: {button_hover}; }}
QPushButton:disabled {{ color: gray; }}
QPushButton[role="ok"] {{ background-color: {ok}; color: {ok_text}; }}
QPushButton[role="ok"]:hover {{ background-color: {ok_hover}; }}
QPushButton[role="cancel"] {{ background-color: {cancel}; color: {cancel_text}; }}
QPushButton[role="cancel"]:hover {{ background-color: {cancel_hover}; }}

QLineEdit, QTextEdit, QComboBox {{
    background-color: {input_bg}; color: black;
    border: 1px solid {border}; padding: 2px 4px;
}}
QComboBox QAbstractItemView {{
    background-color: {input_bg}; color: black;
    selection-background-color: rgb(55, 60, 71); selection-color: white;
}}
QLineEdit[error="true"] {{ background-color: rgb(255, 175, 175); }}

/* read-only text that should look like a label (addresses, balances) */
QLineEdit[display="true"], QTextEdit[display="true"] {{
    background: transparent; color: {text}; border: none;
}}

QLabel#success {{ color: rgb(11, 170, 0); }}
QMenu::item:selected {{ background-color: {menu_selected}; }}
"""


def stylesheet(dark: bool) -> str:
    return _TEMPLATE.format(**(DARK if dark else LIGHT))
