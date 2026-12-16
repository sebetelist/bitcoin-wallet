"""Small widget factories, so pages don't repeat the same 8 lines per widget."""

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtWidgets import QLabel, QLineEdit, QPushButton

from ..services.qr import qr_png_bytes


def font(size=11, bold=False) -> QFont:
    f = QFont('Roboto', size)
    f.setBold(bold)
    return f


def button(text, on_click=None, size=11, width=None, height=None, role=None) -> QPushButton:
    btn = QPushButton(text)
    btn.setFont(font(size))
    btn.setCursor(Qt.PointingHandCursor)
    if width:
        btn.setFixedWidth(width)
    if height:
        btn.setFixedHeight(height)
    if role:
        btn.setProperty('role', role)  # 'ok' / 'cancel' colours, see theme.py
    if on_click:
        btn.clicked.connect(on_click)
    return btn


def label(text='', size=11, bold=False, center=False) -> QLabel:
    lbl = QLabel(text)
    lbl.setFont(font(size, bold))
    if center:
        lbl.setAlignment(Qt.AlignCenter)
    return lbl


def warning_label() -> QLabel:
    lbl = label(center=True)
    lbl.setWordWrap(True)
    return lbl


def line_edit(password=False, read_only=False, display=False) -> QLineEdit:
    edit = QLineEdit()
    edit.setFont(font())
    edit.setMinimumHeight(30)
    if password:
        edit.setEchoMode(QLineEdit.Password)
    if read_only or display:
        edit.setReadOnly(True)
    if display:
        edit.setProperty('display', True)
    # the red "error" highlight goes away as soon as the user types
    edit.textEdited.connect(lambda _text: set_error(edit, False))
    return edit


def set_error(widget, error=True):
    if bool(widget.property('error')) == error:
        return
    widget.setProperty('error', error)
    # Qt re-reads the stylesheet only after re-polishing
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def qr_pixmap(data: str, size: int) -> QPixmap:
    pixmap = QPixmap()
    pixmap.loadFromData(qr_png_bytes(data), 'PNG')
    return pixmap.scaled(size, size, Qt.KeepAspectRatio, Qt.FastTransformation)
