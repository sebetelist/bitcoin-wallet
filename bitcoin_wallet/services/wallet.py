"""Bitcoin (testnet) wallet operations built on the `bit` library.

Every function that talks to the network is blocking: call it from a
worker thread (see ui/worker.py), never directly from a button handler.
"""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

import requests
from bit import PrivateKeyTestnet as Key
from bit.exceptions import InsufficientFunds
from bit.network import currency_to_satoshi_cached, satoshi_to_currency_cached
from bit.transaction import create_new_transaction, sanitize_tx_data

from ..errors import UserError
from ..config import (BROADCAST_TIMEOUT, BROADCAST_URLS, CURRENCIES, ESPLORA_URLS, HTTP_HEADERS,
                      HTTP_TIMEOUT, TX_EXPLORER_URL, WALLETS_DIR)
from .qr import save_qr_png

# testnet addresses: legacy (m/n/2 + base58) or bech32 (tb1...)
_ADDRESS_RE = re.compile(
    r'^([mn2][1-9A-HJ-NP-Za-km-z]{25,34}|tb1[02-9ac-hj-np-z]{8,87})$')


SATOSHI_PER_BTC = Decimal(100_000_000)


# smallest output nodes relay (P2PKH at the default dust relay fee)
DUST_LIMIT = 546


class WalletError(UserError):
    pass


@dataclass
class WalletInfo:
    segwit_address: str
    legacy_address: str
    balances: dict  # currency -> str
    pending: int = 0  # satoshi in unconfirmed transactions (negative = outgoing)


@dataclass
class History:
    segwit_address: str
    legacy_address: str
    transactions: list  # tx hashes, newest first
    unspents: list      # (amount in BTC, confirmations, txid)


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


_FIAT = [c for c in CURRENCIES if c not in ('btc', 'satoshi')]


def fetch_wallet_info(key: Key) -> WalletInfo:
    """Balance of both addresses plus fiat values. All requests run at the
    same time, so this takes as long as the slowest one (~0.2 s), not their sum."""
    with ThreadPoolExecutor(max_workers=2 + len(_FIAT)) as pool:
        rates = [pool.submit(currency_to_satoshi_cached, 1, c) for c in _FIAT]  # warms bit's rate cache
        parts = list(pool.map(_address_balance, (key.address, key.segwit_address)))
        for rate in rates:
            rate.exception()  # wait; a missing rate only hides that currency

    confirmed = sum(c for c, _ in parts)
    pending = sum(p for _, p in parts)
    total = confirmed + pending
    balances = {'btc': satoshi_to_btc(total), 'satoshi': str(total)}
    for currency in _FIAT:
        try:
            balances[currency] = satoshi_to_currency_cached(total, currency)
        except Exception:
            balances[currency] = '—'
    return WalletInfo(key.segwit_address, key.address, balances, pending)


def _address_balance(address: str) -> tuple:
    """(confirmed, unconfirmed) satoshi of one address."""
    error = None
    for base in ESPLORA_URLS:
        try:
            response = requests.get(f'{base}/address/{address}', headers=HTTP_HEADERS, timeout=HTTP_TIMEOUT)
            response.raise_for_status()
            data = response.json()
            chain, mempool = data['chain_stats'], data['mempool_stats']
            return (chain['funded_txo_sum'] - chain['spent_txo_sum'],
                    mempool['funded_txo_sum'] - mempool['spent_txo_sum'])
        except (requests.RequestException, ValueError, KeyError) as exc:
            error = exc  # try the next service
    raise WalletError('Network error, try again later') from error


def fetch_history(key: Key) -> History:
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            transactions = pool.submit(key.get_transactions)
            unspents = pool.submit(key.get_unspents)
            transactions, unspents = transactions.result(), unspents.result()
    except Exception as error:
        raise WalletError('Network error, try again later') from error
    return History(
        segwit_address=key.segwit_address,
        legacy_address=key.address,
        transactions=list(transactions),
        unspents=[(satoshi_to_btc(u.amount), u.confirmations, u.txid) for u in unspents],
    )


def satoshi_to_btc(amount: int) -> str:
    return f'{Decimal(amount) / SATOSHI_PER_BTC:f}'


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
        tx_hex = _create_transaction(key, recipient.strip(), amount, currency, fee)
    except WalletError:
        raise
    except InsufficientFunds as error:
        raise WalletError('Insufficient funds (amount + fee is more than the balance)') from error
    except ValueError as error:
        if 'unspent' in str(error):  # bit's message for an empty wallet
            raise WalletError('Insufficient funds: the wallet is empty') from error
        raise WalletError('Check the entered data: ' + str(error)) from error
    except Exception as error:
        raise WalletError('Network error: could not load the wallet, try again') from error
    # broadcast ourselves instead of key.send(): bit hides the node's reason
    # for rejecting a transaction behind a generic "broadcast failed"
    return TX_EXPLORER_URL + broadcast(tx_hex)


def _create_transaction(key: Key, recipient: str, amount: Decimal, currency: str, fee: int) -> str:
    """Same as key.create_transaction(), but without dust change.

    bit adds a change output for any leftover, even 30 sat; nodes reject a
    transaction with such a tiny ("dust") output. Here a leftover below the
    dust limit is left to the miner as part of the fee instead.
    """
    unspents = key.get_unspents()
    if not unspents:
        raise ValueError('Transactions must have at least one unspent.')
    change_address = key.segwit_address if any(u.segwit for u in unspents) else key.address
    unspents, outputs = sanitize_tx_data(
        unspents, [(recipient, amount, currency)], fee, change_address,
        combine=True, version=key.version)

    if outputs[0][1] < DUST_LIMIT:
        raise WalletError(f'Amount is too small: the network minimum is {DUST_LIMIT} sat')
    if len(outputs) > 1 and outputs[-1][0] == change_address and outputs[-1][1] < DUST_LIMIT:
        outputs.pop()
    return create_new_transaction(key, unspents, outputs)


def broadcast(tx_hex: str) -> str:
    """Sends a signed transaction to the network and returns its txid."""
    for url in BROADCAST_URLS:
        try:
            response = requests.post(url, data=tx_hex, headers=HTTP_HEADERS, timeout=BROADCAST_TIMEOUT)
        except requests.RequestException:
            continue  # try the next service
        if response.ok:
            return response.text.strip()
        if response.status_code == 400:  # the node rejected the transaction itself
            raise WalletError('Transaction rejected by the network: ' + _node_reason(response.text))
    raise WalletError('Network error, transaction not sent: no broadcast service is reachable')


def _node_reason(text: str) -> str:
    """'sendrawtransaction RPC error -26: min relay fee not met' -> 'min relay fee not met'
    (mempool.space wraps the same thing in JSON)."""
    text = text.strip()
    start = text.find('{')
    if start != -1:
        try:
            text = json.loads(text[start:]).get('message', text)
        except (ValueError, AttributeError):
            pass
    text = re.sub(r'^sendrawtransaction RPC error\s*-?\d*:?\s*', '', text)
    return text or 'unknown reason'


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
