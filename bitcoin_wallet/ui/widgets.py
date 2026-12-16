"""Small widget factories, so pages don't repeat the same 8 lines per widget."""

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtWidgets import (QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QVBoxLayout, QWidget)

from ..services.qr import qr_png_bytes

FONT_FAMILY = 'Segoe UI'  # always present on Windows (old code asked for Roboto)
MONO_FAMILY = 'Consolas'


def font(size=10, bold=False, mono=False) -> QFont:
    f = QFont(MONO_FAMILY if mono else FONT_FAMILY, size)
    if bold:
        f.setWeight(QFont.DemiBold)
    return f


def repolish(widget):
    # Qt re-reads the stylesheet for dynamic properties only after re-polishing
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def button(text, on_click=None, size=10, width=None, height=34, role=None) -> QPushButton:
    btn = QPushButton(text)
    btn.setFont(font(size, bold=role == 'ok' and (height or 0) >= 36))
    btn.setCursor(Qt.PointingHandCursor)
    if width:
        btn.setFixedWidth(width)
    if height:
        btn.setFixedHeight(height)
    if role:
        btn.setProperty('role', role)  # 'ok' / 'cancel' / 'link', see theme.py
    if on_click:
        btn.clicked.connect(on_click)
    return btn


def label(text='', size=10, bold=False, center=False, mono=False) -> QLabel:
    lbl = QLabel(text)
    lbl.setFont(font(size, bold, mono))
    if center:
        lbl.setAlignment(Qt.AlignCenter)
    return lbl


class WrapLabel(QLabel):
    """Word-wrapped label that always gets enough height for its lines.

    A plain wrapped QLabel inside a centred fixed-width box is often given the
    height of one line, so the second line hides under the next widget.
    """

    def __init__(self, text=''):
        super().__init__(text)
        self.setWordWrap(True)

    def _fit_height(self):
        if self.wordWrap() and self.width() > 0:
            height = self.heightForWidth(self.width())
            if height > 0 and height != self.minimumHeight():
                self.setMinimumHeight(height)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_height()

    def setText(self, text):
        super().setText(text)
        self._fit_height()


def muted_label(text='', size=10, center=False) -> QLabel:
    lbl = WrapLabel(text)
    lbl.setFont(font(size))
    if center:
        lbl.setAlignment(Qt.AlignCenter)
    lbl.setObjectName('muted')
    return lbl


def field_label(text) -> QLabel:
    lbl = label(text, bold=True)
    lbl.setObjectName('fieldLabel')
    return lbl


class StatusLabel(WrapLabel):
    """One-line message under a form: red for errors, grey for info.
    Hidden while empty, so it doesn't leave a gap."""

    def __init__(self):
        super().__init__()
        self.setObjectName('status')
        self.setFont(font(10))
        self.setAlignment(Qt.AlignCenter)
        self.hide()

    def setText(self, text, info=False):
        self.setProperty('kind', 'info' if info else 'error')
        repolish(self)
        super().setText(text)
        self.setVisible(bool(text))

    def info(self, text):
        self.setText(text, info=True)

    def clear(self):
        super().clear()
        self.hide()


def warning_label() -> StatusLabel:
    return StatusLabel()


def line_edit(password=False, read_only=False, display=False, mono=False) -> QLineEdit:
    edit = QLineEdit()
    edit.setFont(font(10, mono=mono))
    edit.setMinimumHeight(32)
    if password:
        edit.setEchoMode(QLineEdit.Password)
    if read_only or display:
        edit.setReadOnly(True)
    if display:
        edit.setProperty('display', True)
        edit.setMinimumHeight(24)
    # the red "error" highlight goes away as soon as the user types
    edit.textEdited.connect(lambda _text: set_error(edit, False))
    edit.setContextMenuPolicy(Qt.CustomContextMenu)
    edit.customContextMenuRequested.connect(lambda pos: _show_context_menu(edit, pos))
    return edit


def _show_context_menu(edit: QLineEdit, pos):
    """The standard Cut/Copy/Paste menu, but Paste is always available in an
    editable field. Qt greys it out when the Windows clipboard happens to be
    busy at the moment the menu opens, even though it holds text."""
    menu = edit.createStandardContextMenu()
    if not edit.isReadOnly():
        for action in menu.actions():
            if action.objectName() == 'edit-paste' or action.text().startswith('&Paste'):
                action.setEnabled(True)
    menu.exec_(edit.mapToGlobal(pos))
    menu.deleteLater()


def set_error(widget, error=True):
    if bool(widget.property('error')) == error:
        return
    widget.setProperty('error', error)
    repolish(widget)


def qr_pixmap(data: str, size: int) -> QPixmap:
    pixmap = QPixmap()
    pixmap.loadFromData(qr_png_bytes(data), 'PNG')
    return pixmap.scaled(size, size, Qt.KeepAspectRatio, Qt.FastTransformation)


def qr_label(size) -> QLabel:
    lbl = QLabel()
    lbl.setObjectName('qr')
    lbl.setFixedSize(size + 8, size + 8)  # + padding from the stylesheet
    lbl.setAlignment(Qt.AlignCenter)
    return lbl


def card(width=None, spacing=10):
    """Rounded panel the page content sits on. Returns (frame, its layout)."""
    frame = QFrame()
    frame.setObjectName('card')
    if width:
        frame.setFixedWidth(width)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(22, 18, 22, 18)
    layout.setSpacing(spacing)
    return frame, layout


def form_box(width):
    """A card with a two-column form: labels on the left, fields filling the
    rest. Returns (card, form layout); add the card to a page centred."""
    frame, outer = card(width)
    form = QFormLayout()
    form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
    form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
    form.setHorizontalSpacing(12)
    form.setVerticalSpacing(10)
    outer.addLayout(form)
    return frame, form


def row(*items, spacing=8) -> QHBoxLayout:
    """Horizontal row; an int item adds a stretch with that factor."""
    layout = QHBoxLayout()
    layout.setSpacing(spacing)
    for item in items:
        if isinstance(item, int):
            layout.addStretch(item)
        elif isinstance(item, QWidget):
            layout.addWidget(item)
        else:
            layout.addLayout(item)
    return layout
