"""Bitcoin (testnet) wallet operations built on the `bit` library.

Every function that talks to the network is blocking: call it from a
worker thread (see ui/worker.py), never directly from a button handler.
"""

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from bit import PrivateKeyTestnet as Key
from bit.exceptions import InsufficientFunds

from ..errors import UserError
from ..config import CURRENCIES, TX_EXPLORER_URL, WALLETS_DIR
from .qr import save_qr_png

# testnet addresses: legacy (m/n/2 + base58) or bech32 (tb1...)
_ADDRESS_RE = re.compile(
    r'^([mn2][1-9A-HJ-NP-Za-km-z]{25,34}|tb1[02-9ac-hj-np-z]{8,87})$')


class WalletError(UserError):
    pass


@dataclass
class WalletInfo:
    segwit_address: str
    legacy_address: str
    balances: dict  # currency -> str


@dataclass
class NewWallet:
    private_key: str
    legacy_address: str
    segwit_address: str
    file: str  # wallet.txt path, relative to the project folder


def load_key(wif: str) -> Key:
    try:
        return Key(wif.strip())
    except (ValueError, TypeError) as error:
        raise WalletError('Invalid private key') from error


def new_key() -> Key:
    return Key()


def is_valid_address(address: str) -> bool:
    return bool(_ADDRESS_RE.match(address.strip()))


def fetch_wallet_info(key: Key) -> WalletInfo:
    try:
        # one network request for the unspents; the old code called
        # get_balance() five times = five requests
        key.get_unspents()
        balances = {currency: key.balance_as(currency) for currency in CURRENCIES}
    except Exception as error:
        raise WalletError('Network error, try again later') from error
    return WalletInfo(key.segwit_address, key.address, balances)


def fetch_history(key: Key) -> str:
    try:
        transactions = key.get_transactions()
        unspents = key.get_unspents()
    except Exception as error:
        raise WalletError('Network error, try again later') from error
    lines = ['SegWit: ' + key.segwit_address, '', 'Hashes:']
    lines += transactions or ['—']
    lines += ['', 'Unspents:']
    lines += [str(u) for u in unspents] or ['—']
    return '\n'.join(lines)


def parse_amount(text: str) -> Decimal:
    try:
        amount = Decimal(text.strip().replace(',', '.'))
    except InvalidOperation as error:
        raise WalletError('Amount must be a number') from error
    if not amount.is_finite() or amount <= 0:
        raise WalletError('Amount must be greater than zero')
    return amount


def parse_fee(text: str) -> int:
    try:
        fee = int(text.strip())
    except ValueError as error:
        raise WalletError('Fee must be a whole number (sat/vB)') from error
    if fee <= 0:
        raise WalletError('Fee must be greater than zero')
    return fee


def send(key: Key, recipient: str, amount: Decimal, currency: str, fee: int) -> str:
    """Sends coins and returns the explorer link of the transaction."""
    try:
        tx_hash = key.send([(recipient.strip(), amount, currency)], fee=fee)
    except InsufficientFunds as error:
        raise WalletError('Insufficient funds') from error
    except ValueError as error:
        if 'unspent' in str(error):  # bit's message for an empty wallet
            raise WalletError('Insufficient funds: the wallet is empty') from error
        raise WalletError('Check the entered data: ' + str(error)) from error
    except Exception as error:
        raise WalletError('Network error, transaction not sent') from error
    return TX_EXPLORER_URL + tx_hash


def generate_wallet() -> NewWallet:
    """Creates a new key and saves it to wallets/<address>/ with QR codes."""
    key = new_key()
    folder = WALLETS_DIR / key.address
    folder.mkdir(parents=True, exist_ok=True)
    save_qr_png(key.address, folder / 'Public.png')
    save_qr_png(key.segwit_address, folder / 'SegWit.png')
    (folder / 'wallet.txt').write_text(
        f'Private key:{key.to_wif()}\n'
        f'Public address:{key.address}\n'
        f'SegWit address:{key.segwit_address}', encoding='utf-8')
    return NewWallet(key.to_wif(), key.address, key.segwit_address,
                     str((folder / 'wallet.txt').relative_to(WALLETS_DIR.parent)))
