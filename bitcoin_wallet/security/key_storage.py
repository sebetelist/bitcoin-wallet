"""Stores users' private keys encrypted with GnuPG (AES256, user's password)."""

import shutil
from pathlib import Path

from decouple import config
from gnupg import GPG

from ..config import ENCRYPTED_DIR
from ..errors import UserError

# where gpg usually lives on Windows when it isn't on PATH
_GPG_CANDIDATES = (
    r'C:\Program Files (x86)\GnuPG\bin\gpg.exe',   # Gpg4win
    r'C:\Program Files\GnuPG\bin\gpg.exe',
    r'C:\Program Files\Git\usr\bin\gpg.exe',       # bundled with Git for Windows
)


class KeyStorageError(UserError):
    pass


_gpg = None


def _find_gpg_binary() -> str:
    # GPG_BINARY in .env overrides the search
    override = config('GPG_BINARY', default='')
    if override:
        return override
    found = shutil.which('gpg')
    if found:
        return found
    for candidate in _GPG_CANDIDATES:
        if Path(candidate).is_file():
            return candidate
    return 'gpg'


def _get_gpg() -> GPG:
    # created lazily: if GnuPG isn't installed the app still starts,
    # only login/registration report the problem
    global _gpg
    if _gpg is None:
        try:
            _gpg = GPG(gpgbinary=_find_gpg_binary())
        except (OSError, RuntimeError) as error:
            raise KeyStorageError(
                'GnuPG not found: install Gpg4win or set GPG_BINARY in .env') from error
        _gpg.encoding = 'utf-8'
    return _gpg


def _key_file(username: str):
    return ENCRYPTED_DIR / (username + '.dat')


def save_private_key(username: str, password: str, private_key: str):
    result = _get_gpg().encrypt(private_key, recipients=None,
                                symmetric='AES256', passphrase=password)
    if not result.ok:
        raise KeyStorageError('Encryption failed: ' + result.status)
    ENCRYPTED_DIR.mkdir(exist_ok=True)
    _key_file(username).write_text(str(result), encoding='utf-8')


def load_private_key(username: str, password: str) -> str:
    try:
        cipher = _key_file(username).read_text(encoding='utf-8')
    except FileNotFoundError as error:
        raise KeyStorageError('Key file not found') from error
    result = _get_gpg().decrypt(cipher, passphrase=password)
    if not result.ok:
        raise KeyStorageError('Decryption failed: ' + result.status)
    return str(result).strip()
