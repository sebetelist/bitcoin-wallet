"""Network fee and BTC price from public APIs (primary source + fallback)."""

import requests

from ..config import FEE_SOURCES, HTTP_HEADERS, HTTP_TIMEOUT, PRICE_SOURCES


def _get_json(url):
    response = requests.get(url, headers=HTTP_HEADERS, timeout=HTTP_TIMEOUT)
    response.raise_for_status()
    return response.json()


def fetch_fee():
    """Recommended fee in sat/vB as int, or None if every source failed."""
    try:
        # mempool.space: {"fastestFee": .., "halfHourFee": .., ...}
        return int(_get_json(FEE_SOURCES[0])['halfHourFee'])
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        print('mempool.space (fees) unavailable:', error)
    try:
        # blockstream.info: {"1": 30.1, "3": 25.4, "6": ...}
        data = _get_json(FEE_SOURCES[1])
        return round(data.get('3') or data['6'])
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        print('blockstream.info (fees) unavailable:', error)
    return None


def fetch_price():
    """BTC price in USD as float, or None if every source failed."""
    try:
        # mempool.space: {"USD": .., "EUR": .., ...}
        return float(_get_json(PRICE_SOURCES[0])['USD'])
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        print('mempool.space (prices) unavailable:', error)
    try:
        # blockchain.info: {"USD": {"last": 12345.6, ...}, ...}
        return float(_get_json(PRICE_SOURCES[1])['USD']['last'])
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        print('blockchain.info (prices) unavailable:', error)
    return None


def format_price(price) -> str:
    return '$ N/A' if price is None else f'$ {price:,.2f}'
