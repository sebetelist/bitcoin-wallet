"""QR code helpers. Codes are rendered in memory: no temporary image files."""

from io import BytesIO

import qrcode


def _make(data: str):
    return qrcode.make(data, border=2)


def save_qr_png(data: str, path):
    _make(data).save(str(path))


def qr_png_bytes(data: str) -> bytes:
    buffer = BytesIO()
    _make(data).save(buffer, format='PNG')
    return buffer.getvalue()
