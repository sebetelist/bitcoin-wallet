"""Warning e-mail sent when an account gets locked.

Needs `fromx` (sender Gmail address) and `pass_bot` (Gmail app password)
in the .env file; without them the e-mail is skipped.
"""

import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from threading import Thread

from decouple import UndefinedValueError, config

from ..config import TIME_FORMAT


def _send(to: str, unlock_at: datetime):
    try:
        sender = config('fromx')
        app_password = config('pass_bot')
    except UndefinedValueError as error:
        print('Cannot send warning e-mail, .env is not configured:', error)
        return

    message = MIMEText(
        'Someone tried to log into your BitcoinWallet account.\n'
        'After three unsuccessful attempts, we were forced to block your account.\n'
        'Your account will be unlocked in two hours. Unlock time '
        + unlock_at.strftime(TIME_FORMAT))
    message['Subject'] = 'Your account has been blocked.'
    message['From'] = sender
    message['To'] = to

    try:
        with smtplib.SMTP('smtp.gmail.com', 587, timeout=15) as smtp:
            smtp.starttls()
            smtp.login(sender, app_password)
            smtp.sendmail(sender, to, message.as_string())
    except (smtplib.SMTPException, OSError) as error:
        print('Failed to send warning e-mail:', error)


def send_lock_warning(to: str, unlock_at: datetime):
    """Sends in the background so the UI doesn't wait for SMTP."""
    Thread(target=_send, args=(to, unlock_at), daemon=True).start()
