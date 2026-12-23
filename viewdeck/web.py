"""The youtube.com view used for watching without an account."""
from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication

from . import config

HOME = "https://www.youtube.com/"
_STAY = ("youtube.com", "youtu.be", "youtube-nocookie.com", "consent.google.com")


def classify(url: QUrl) -> str:
    """'stay' in the app, 'signin' (Google refuses embedded browsers) or 'external'."""
    host = url.host().lower()
    if url.scheme() in ("about", "data", "blob"):
        return "stay"
    if host == "accounts.google.com" or url.path() == "/signin":
        return "signin"
    if any(host == d or host.endswith("." + d) for d in _STAY):
        return "stay"
    return "external"


class _Page(QWebEnginePage):
    def __init__(self, profile, view):
        super().__init__(profile, view)
        self.view_widget = view

    def acceptNavigationRequest(self, url, nav_type, is_main_frame):
        kind = classify(url) if is_main_frame else "stay"
        if kind == "signin":
            self.view_widget.signin_requested.emit()
            return False
        if kind == "external":
            QDesktopServices.openUrl(url)
            return False
        return True


class YouTubeSite(QWebEngineView):
    signin_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        # A named profile keeps cookies, such as the consent choice, between runs.
        profile = QWebEngineProfile("viewdeck", QApplication.instance())
        folder = config.data_dir() / "web"
        profile.setPersistentStoragePath(str(folder / "storage"))
        profile.setCachePath(str(folder / "cache"))
        page = _Page(profile, self)
        page.settings().setAttribute(page.settings().WebAttribute.FullScreenSupportEnabled, True)
        self.setPage(page)

    def createWindow(self, window_type):
        return self  # links that ask for a new window open here

    def home(self):
        self.load(QUrl(HOME))
