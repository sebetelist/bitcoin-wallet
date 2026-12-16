"""Runs blocking work (network, GnuPG, NTP) in a thread pool so the window
never freezes. Callbacks are delivered back on the GUI thread."""

import traceback

from PyQt5.QtCore import QObject, QRunnable, QThreadPool, pyqtSignal

from ..errors import UserError


class _Signals(QObject):
    done = pyqtSignal(object)
    failed = pyqtSignal(object)


class _Task(QRunnable):
    def __init__(self, fn, args, kwargs):
        super().__init__()
        self.setAutoDelete(False)
        self.fn, self.args, self.kwargs = fn, args, kwargs
        self.signals = _Signals()

    def run(self):
        try:
            result = self.fn(*self.args, **self.kwargs)
        except Exception as error:  # reported to the GUI, never lost silently
            if not isinstance(error, UserError):
                traceback.print_exc()
            self.signals.failed.emit(error)
        else:
            self.signals.done.emit(result)


# keeps running tasks (and their signal objects) alive
_active = set()


def run_async(fn, *args, on_done=None, on_error=None, **kwargs):
    task = _Task(fn, args, kwargs)
    if on_done:
        task.signals.done.connect(on_done)
    if on_error:
        task.signals.failed.connect(on_error)
    task.signals.done.connect(lambda _: _active.discard(task))
    task.signals.failed.connect(lambda _: _active.discard(task))
    _active.add(task)
    QThreadPool.globalInstance().start(task)


def error_text(error: Exception) -> str:
    if isinstance(error, UserError):
        return str(error)
    return 'Something went wrong: ' + (str(error) or type(error).__name__)
