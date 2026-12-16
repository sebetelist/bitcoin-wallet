"""Paths and constants shared by the whole application."""

from pathlib import Path

# project root (the folder that contains BitcoinWallet.py)
BASE_DIR = Path(__file__).resolve().parent.parent

ASSETS_DIR = BASE_DIR / 'assets'
DATABASE_PATH = BASE_DIR / 'database.db'
SETTINGS_PATH = BASE_DIR / 'config.ini'
ENCRYPTED_DIR = BASE_DIR / 'encrypted'
WALLETS_DIR = BASE_DIR / 'wallets'

WINDOW_SIZE = (640, 540)

# network
HTTP_TIMEOUT = 5
HTTP_HEADERS = {'User-Agent': 'BitcoinWallet/2.0'}

FEE_SOURCES = (
    'https://mempool.space/api/v1/fees/recommended',
    'https://blockstream.info/api/fee-estimates',
)
PRICE_SOURCES = (
    'https://mempool.space/api/v1/prices',
    'https://blockchain.info/ticker',
)
WORDLIST_URL = 'https://www.mit.edu/~ecprice/wordlist.10000'

NTP_SERVERS = ('ntp2.time.in.ua', 'pool.ntp.org')

# blockchain.com dropped testnet; mempool.space still shows testnet3
TX_EXPLORER_URL = 'https://mempool.space/testnet/tx/'
# Esplora APIs (testnet3), fastest first. Used for balances and to broadcast
# transactions: bit's own backends are slow, partly dead, and hide errors.
ESPLORA_URLS = (
    'https://mempool.space/testnet/api',
    'https://blockstream.info/testnet/api',
)
BROADCAST_URLS = tuple(url + '/tx' for url in ESPLORA_URLS)
BROADCAST_TIMEOUT = 15

# login lockout
MAX_LOGIN_ATTEMPTS = 3
LOCK_HOURS = 2
TIME_FORMAT = '%Y-%m-%d %H:%M:%S'

# currencies shown in the balance view, in display order
CURRENCIES = ('btc', 'satoshi', 'usd', 'eur', 'rub')


def asset(name: str) -> str:
    return str(ASSETS_DIR / name)
