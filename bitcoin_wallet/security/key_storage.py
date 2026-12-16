"""Stores users' private keys encrypted with GnuPG (AES256, user's password)."""

from gnupg import GPG

from ..config import ENCRYPTED_DIR
from ..errors import UserError


class KeyStorageError(UserError):
    pass


_gpg = None


def _get_gpg() -> GPG:
    # created lazily: if GnuPG isn't installed the app still starts,
    # only login/registration report the problem
    global _gpg
    if _gpg is None:
        try:
            _gpg = GPG()
        except (OSError, RuntimeError) as error:
            raise KeyStorageError('GnuPG is not installed') from error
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
