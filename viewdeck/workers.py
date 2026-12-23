"""Run blocking calls off the GUI thread."""
from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal

_alive = set()  # keep signal objects referenced until delivery


class _Signals(QObject):
    done = Signal(object, object)  # result, exception

    def __init__(self, callback):
        super().__init__()
        self.callback = callback
        self.done.connect(self._deliver)

    def _deliver(self, result, error):
        _alive.discard(self)
        self.callback(result, error)


class _Job(QRunnable):
    def __init__(self, function, signals):
        super().__init__()
        self.function, self.signals = function, signals

    def run(self):
        try:
            result, error = self.function(), None
        except Exception as exc:  # reported to the UI
            result, error = None, exc
        try:
            self.signals.done.emit(result, error)
        except RuntimeError:  # application is shutting down
            pass


def run(function, callback):
    """callback(result, error) is called on the GUI thread."""
    signals = _Signals(callback)
    _alive.add(signals)
    QThreadPool.globalInstance().start(_Job(function, signals))
