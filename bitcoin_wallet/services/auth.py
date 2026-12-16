"""Registration and login rules (no UI code here)."""

import re
from datetime import timedelta

from ..config import LOCK_HOURS, MAX_LOGIN_ATTEMPTS
from ..db import Database
from ..errors import UserError
from ..security import key_storage
from ..security.passwords import hash_password, is_legacy, new_salt, verify_password
from . import clock, mailer
from .wallet import load_key, new_key

EMAIL_RE = re.compile(r'^[\w.+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$')


class AuthError(UserError):
    """Error with a message that can be shown to the user as is."""


class AccountLocked(AuthError):
    def __init__(self, remaining: timedelta):
        remaining = timedelta(seconds=max(0, int(remaining.total_seconds())))
        super().__init__(f'Locked out for {remaining}')


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email))


def register(db: Database, email: str, password: str, private_key: str = '') -> None:
    """Creates an account. Without `private_key` a new wallet key is generated."""
    if not is_valid_email(email):
        raise AuthError('This value is not a valid email address')
    if not password:
        raise AuthError('Generate a password first')
    if db.user_exists(email):
        raise AuthError('An account with that email already exists')

    key = load_key(private_key) if private_key else new_key()
    try:
        # encrypt first: if GnuPG fails, no half-created account is left in the DB
        key_storage.save_private_key(email, password, key.to_wif())
    except key_storage.KeyStorageError as error:
        raise AuthError(str(error)) from error

    salt = new_salt()
    db.add_user(email, hash_password(password, salt), salt, clock.now())


def login(db: Database, email: str, password: str) -> str:
    """Checks credentials and returns the user's decrypted private key (WIF)."""
    user = db.get_user(email)
    if user is None:
        raise AuthError('The username or password is incorrect')

    now = clock.now()
    if user.locked_until is not None:
        if now < user.locked_until:
            raise AccountLocked(user.locked_until - now)
        db.reset_lock(email)  # the lock has expired

    if not verify_password(password, user.salt, user.password_hash):
        attempts = db.register_failed_attempt(email)
        if attempts >= MAX_LOGIN_ATTEMPTS:
            unlock_at = now + timedelta(hours=LOCK_HOURS)
            db.lock(email, unlock_at)
            mailer.send_lock_warning(email, unlock_at)
            raise AccountLocked(unlock_at - now)
        raise AuthError('The username or password is incorrect')

    db.reset_lock(email)
    if is_legacy(user.password_hash):
        db.update_password_hash(email, hash_password(password, user.salt))

    try:
        return key_storage.load_private_key(email, password)
    except key_storage.KeyStorageError as error:
        raise AuthError(str(error)) from error
