"""SQLite storage for user accounts."""

import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime
from functools import wraps
from typing import Optional

from .config import DATABASE_PATH, TIME_FORMAT

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE,
    password        TEXT,
    salt            TEXT,
    date_of_reg     TEXT,
    time_of_reg     TEXT,
    login_count     INTEGER DEFAULT 0,
    block           INTEGER DEFAULT 0,
    time_to_unblock TEXT
);
"""


def _locked(method):
    """Serialises access: the connection is shared with worker threads."""
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return wrapper


@dataclass
class User:
    username: str
    password_hash: str
    salt: str
    failed_attempts: int
    locked_until: Optional[datetime]


class Database:
    def __init__(self, path=DATABASE_PATH):
        # check_same_thread=False: login runs in a worker thread
        self._conn = sqlite3.connect(str(path), check_same_thread=False)
        self._lock = threading.RLock()
        self._conn.executescript(SCHEMA)

    @_locked
    def close(self):
        self._conn.close()

    @_locked
    def user_exists(self, username: str) -> bool:
        row = self._conn.execute(
            'SELECT 1 FROM users WHERE username = ?', (username,)).fetchone()
        return row is not None

    @_locked
    def get_user(self, username: str) -> Optional[User]:
        row = self._conn.execute(
            'SELECT username, password, salt, login_count, time_to_unblock '
            'FROM users WHERE username = ?', (username,)).fetchone()
        if row is None:
            return None
        locked_until = datetime.strptime(row[4], TIME_FORMAT) if row[4] else None
        return User(row[0], row[1], row[2], row[3] or 0, locked_until)

    @_locked
    def add_user(self, username, password_hash, salt, registered_at: datetime):
        with self._conn:
            self._conn.execute(
                'INSERT INTO users(username, password, salt, date_of_reg, time_of_reg) '
                'VALUES (?, ?, ?, ?, ?)',
                (username, password_hash, salt,
                 registered_at.strftime('%Y-%m-%d'),
                 registered_at.strftime('%H:%M:%S')))

    @_locked
    def update_password_hash(self, username, password_hash):
        with self._conn:
            self._conn.execute('UPDATE users SET password = ? WHERE username = ?',
                               (password_hash, username))

    @_locked
    def register_failed_attempt(self, username) -> int:
        """Increments the failed-login counter and returns the new value."""
        with self._conn:
            self._conn.execute(
                'UPDATE users SET login_count = login_count + 1 WHERE username = ?',
                (username,))
        row = self._conn.execute(
            'SELECT login_count FROM users WHERE username = ?', (username,)).fetchone()
        return row[0] if row else 0

    @_locked
    def lock(self, username, until: datetime):
        with self._conn:
            self._conn.execute(
                'UPDATE users SET block = 1, time_to_unblock = ? WHERE username = ?',
                (until.strftime(TIME_FORMAT), username))

    @_locked
    def reset_lock(self, username):
        with self._conn:
            self._conn.execute(
                'UPDATE users SET login_count = 0, block = 0, time_to_unblock = NULL '
                'WHERE username = ?', (username,))
