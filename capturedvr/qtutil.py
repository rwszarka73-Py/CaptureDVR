"""Small Qt helpers: load Qt Designer .ui files into a class, and run work off the UI thread."""

import os

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtUiTools import QUiLoader

UI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")


class _UiLoader(QUiLoader):
    """Loads a .ui file *into* an existing widget, so every named control becomes self.<name>."""

    def __init__(self, base):
        super().__init__(base)
        self._base = base

    def createWidget(self, class_name, parent=None, name=""):
        if parent is None and self._base is not None:
            return self._base
        w = super().createWidget(class_name, parent, name)
        if name:
            setattr(self._base, name, w)
        return w

    def createLayout(self, class_name, parent=None, name=""):
        lay = super().createLayout(class_name, parent, name)
        if name:
            setattr(self._base, name, lay)
        return lay


def load_ui(base, ui_file: str):
    loader = _UiLoader(base)
    loader.load(os.path.join(UI_DIR, ui_file))


# ---------------------------------------------------------------- background work
class _Signals(QObject):
    done = Signal(object, object)   # (result, exception)


class _Task(QRunnable):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn
        self.signals = _Signals()

    def run(self):
        try:
            r, e = self.fn(), None
        except Exception as ex:   # noqa: BLE001
            r, e = None, ex
        self.signals.done.emit(r, e)


_alive = set()


def run_bg(fn, callback=None):
    """Runs fn() on a worker thread; callback(result, error) runs back on the UI thread."""
    task = _Task(fn)
    _alive.add(task.signals)

    def finished(r, e):
        _alive.discard(task.signals)
        if callback:
            callback(r, e)

    task.signals.done.connect(finished)
    task.setAutoDelete(True)
    QThreadPool.globalInstance().start(task)
