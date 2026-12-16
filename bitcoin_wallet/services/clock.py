"""Current time from an NTP server, so the lockout can't be bypassed by
changing the computer clock. Falls back to the local clock when offline."""

from datetime import datetime

import ntplib

from ..config import NTP_SERVERS


def now() -> datetime:
    client = ntplib.NTPClient()
    for server in NTP_SERVERS:
        try:
            response = client.request(server, version=3, timeout=3)
            return datetime.fromtimestamp(response.tx_time).replace(microsecond=0)
        except (ntplib.NTPException, OSError) as error:
            print(f'NTP server {server} unavailable:', error)
    return datetime.now().replace(microsecond=0)
