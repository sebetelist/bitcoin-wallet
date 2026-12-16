"""BitcoinWallet launcher. The code lives in the bitcoin_wallet package.

Double-clicking this file starts it with the system Python, which doesn't
have the dependencies; in that case the app is relaunched with venv's
pythonw.exe (no console window).
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / 'venv'
VENV_PYTHONW = VENV_DIR / 'Scripts' / 'pythonw.exe'


def _running_in_venv() -> bool:
    return Path(sys.prefix).resolve() == VENV_DIR.resolve()


def _fail(message):
    print(message)
    input('\nPress Enter to exit...')  # keep the console open to read the error
    sys.exit(1)


if __name__ == '__main__':
    if not _running_in_venv() and VENV_PYTHONW.exists():
        subprocess.Popen([str(VENV_PYTHONW), str(Path(__file__).resolve()), *sys.argv[1:]],
                         cwd=str(ROOT))
        sys.exit(0)

    try:
        from bitcoin_wallet.app import main
    except ImportError as error:
        _fail(f'Missing dependency: {error}\n\n'
              'Create the virtual environment first:\n'
              '  python -m venv venv\n'
              '  venv\\Scripts\\pip install -r requirements.txt')
    main()
