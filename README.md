# BitcoinWallet

A desktop Bitcoin wallet written in Python and PyQt5: create wallets, check
balances, send coins, browse transactions, and keep accounts with an
encrypted private key.

> ⚠️ **Testnet only.** The wallet runs on the Bitcoin test network (testnet3).
> Testnet coins have no value and are given away for free. Do not use this
> program with real bitcoins.

<p align="center">
  <img src="docs/account.png" width="49%" alt="Wallet after login">
  <img src="docs/home.png" width="49%" alt="Home screen">
</p>

## Features

- **New wallet**: generates a key and saves it, together with QR codes of
  its addresses, to the `wallets/` folder.
- **Balance** of any key in BTC, satoshi, USD, EUR and RUB, plus the current
  BTC price. Unconfirmed incoming coins are shown on a separate line.
- **Send** to any testnet address with a chosen fee (sat/vB) and an amount in
  BTC, satoshi or fiat. After sending you get a QR code and an explorer link
  to the transaction. If the network rejects a transaction, the app shows
  the reason.
- **Transactions**: a list of transaction hashes linking to
  [mempool.space](https://mempool.space/testnet) and a table of unspent
  outputs (UTXOs).
- **Accounts**: sign up with an e-mail and a generated passphrase. The private
  key is stored encrypted (GnuPG, AES-256) and decrypted only at login.
- **Login protection**: after 3 wrong passwords the account is locked for
  2 hours, and the owner can get a warning e-mail.
- **Light and dark themes** (*Settings* menu).

<p align="center">
  <img src="docs/transactions.png" width="49%" alt="Transaction history">
  <img src="docs/register-light.png" width="49%" alt="Sign up, light theme">
</p>

## Installation

You need **Python 3.10+** and **GnuPG** (for accounts).

```powershell
git clone https://github.com/sebetelist/bitcoin-wallet.git
cd bitcoin-wallet
python -m venv venv
venv\Scripts\pip install -r requirements.txt
```

On Python 3.14, `coincurve` (a dependency of `bit`) may fail to build from
source. If so, install its prebuilt wheel first:

```powershell
venv\Scripts\pip install --only-binary=:all: coincurve
```

**GnuPG.** On Windows the app finds `gpg.exe` from
[Gpg4win](https://gpg4win.org) or from Git for Windows on its own. If it is
installed somewhere else, set its path in `.env` (see below). On Linux and
macOS, `gpg` just needs to be on your `PATH`.

## Running

Double-click `BitcoinWallet.py`: the script relaunches itself with
`venv\Scripts\pythonw.exe`, without a console window. Or run it from a
terminal:

```powershell
venv\Scripts\python BitcoinWallet.py
```

## Getting testnet coins

1. Create a wallet (*Generate wallet*) or log in, and copy the
   **legacy address** (starts with `m` or `n`). Every faucet accepts it.
2. Request coins from a **testnet3** faucet, such as
   [bitcoinfaucet.uo1.net](https://bitcoinfaucet.uo1.net) or
   [coinfaucet.eu](https://coinfaucet.eu/en/btc-testnet/).
   Testnet4 faucets (including the one on mempool.space) won't work: that is
   a different network.
3. Wait for a confirmation and click *Refresh*.

When you are done testing, send the coins back to the faucet so others can
use them.

## Configuration (`.env`)

A `.env` file in the project root is optional. All settings:

| Variable     | Purpose                                                              |
|--------------|----------------------------------------------------------------------|
| `fromx`      | Gmail address that sends the account-lock warnings                   |
| `pass_bot`   | [App password](https://myaccount.google.com/apppasswords) for that address |
| `GPG_BINARY` | Full path to `gpg.exe` if the app can't find it on its own            |

```ini
fromx=wallet.bot@gmail.com
pass_bot=abcdabcdabcdabcd
GPG_BINARY=C:\Program Files (x86)\GnuPG\bin\gpg.exe
```

Without `fromx` and `pass_bot` everything still works; lock warnings just
aren't e-mailed.

## Where data is stored

| Path          | Contents                                                          |
|---------------|-------------------------------------------------------------------|
| `wallets/`    | Generated wallets: private key and address QR codes                |
| `encrypted/`  | Encrypted account keys                                             |
| `database.db` | Accounts: e-mail, password hash (scrypt), failed login counter     |
| `config.ini`  | Selected theme                                                     |

`wallets/`, `encrypted/`, `database.db` and `.env` are listed in
`.gitignore` and never get committed. **Don't share them**: keys in
`wallets/` are stored in plain text.

## Project structure

```
BitcoinWallet.py          entry point (relaunches with the venv)
bitcoin_wallet/
├── app.py                QApplication setup
├── config.py             paths, API endpoints, constants
├── db.py                 SQLite: accounts and lockouts
├── security/
│   ├── passwords.py      password hashing (scrypt)
│   ├── passphrase.py     passphrase generation
│   └── key_storage.py    key encryption with GnuPG
├── services/
│   ├── wallet.py         keys, balance, history, sending transactions
│   ├── auth.py           sign up, login, lockout
│   ├── market.py         BTC price and recommended fee
│   ├── mailer.py         account-lock e-mail
│   ├── clock.py          time from NTP servers
│   └── qr.py             QR codes
└── ui/
    ├── main_window.py    window, navigation, menu
    ├── theme.py          light and dark themes
    ├── widgets.py        shared UI building blocks
    ├── wallet_view.py    addresses, balance and QR panel
    └── pages/            screens: home, login, register, generate,
                          balance, send, history, account
```

All network requests run in background threads, so the UI never freezes.
Balances and broadcasting use the Esplora API (mempool.space, with
blockstream.info as a fallback); transactions are signed with the
[bit](https://github.com/ofek/bit) library.

## License

[Apache 2.0](LICENSE.md)
