"""Password hashing.

New accounts use scrypt. Old accounts were stored as sha3_256(password + salt);
they are still accepted and silently upgraded to scrypt on the next login.
"""

import hashlib
import hmac
from uuid import uuid4

_PREFIX = 'scrypt$'


def new_salt() -> str:
    return uuid4().hex


def hash_password(password: str, salt: str) -> str:
    digest = hashlib.scrypt(password.encode(), salt=salt.encode(),
                            n=2 ** 14, r=8, p=1, dklen=32)
    return _PREFIX + digest.hex()


def _legacy_hash(password: str, salt: str) -> str:
    return hashlib.sha3_256(password.encode() + salt.encode()).hexdigest()


def is_legacy(stored_hash: str) -> bool:
    return not stored_hash.startswith(_PREFIX)


def verify_password(password: str, salt: str, stored_hash: str) -> bool:
    expected = _legacy_hash(password, salt) if is_legacy(stored_hash) \
        else hash_password(password, salt)
    return hmac.compare_digest(expected, stored_hash)
