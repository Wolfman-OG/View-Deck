"""The Viewdeck window: YouTube's TV interface, inside the app."""
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QActionGroup, QColor, QKeySequence, QShortcut
from PySide6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineProfile, QWebEngineScript, QWebEngineSettings)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QMainWindow, QMessageBox

from . import APP_NAME, __version__, config, external, theme, touch, tv
from .helpview import HelpDialog


def make_profile(parent) -> QWebEngineProfile:
    """A saved browser profile, so accounts stay signed in."""
    profile = QWebEngineProfile("tv", parent)
    profile.setPersistentStoragePath(str(config.data_dir() / "tv"))
    profile.setCachePath(str(config.data_dir() / "cache"))
    profile.setPersistentCookiesPolicy(QWebEngineProfile.ForcePersistentCookies)
    profile.setHttpUserAgent(tv.user_agent())
    hints = profile.clientHints()
    version = tv.COBALT.split("-")[0].rsplit(".", 1)[0]
    hints.setFullVersionList({APP_NAME: version})
    hints.setFullVersion(version)
    hints.setPlatform("Starboard")
    hints.setPlatformVersion("")
    hints.setArch("x86")
    hints.setBitness("64")
    hints.setIsMobile(False)
    hints.setIsWow64(False)
    hints.setAllClientHintsEnabled(True)
    hints.setModel("")
    return profile


class Page(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, is_main_frame):
        if not is_main_frame or tv.allowed_in_window(url.toString()):
            return True
        external.open_url(url.toString())
        return False

    def createWindow(self, _kind):
        # Links that ask for a new window open in the system browser.
        popup = QWebEnginePage(self.profile(), self)
        popup.urlChanged.connect(
            lambda url: (external.open_url(url.toString()), popup.deleteLater()))
        return popup


class MainWindow(QMainWindow):
    def __init__(self, app, profile=None):
        super().__init__()
        self.app = app
        settings = config.load_settings()
        self.theme_choice = settings.get("theme", "dark")
        self.touch_mode = settings.get("touch", "auto")
        self.setWindowTitle(APP_NAME)
        self.resize(1200, 720)

        self.view = QWebEngineView()
        self.page = Page(profile or make_profile(app), self.view)
        self.page.setBackgroundColor(QColor("#0f0f0f"))
        web = self.page.settings()
        web.setAttribute(QWebEngineSettings.FullScreenSupportEnabled, True)
        web.setAttribute(QWebEngineSettings.PlaybackRequiresUserGesture, False)
        self.page.fullScreenRequested.connect(self._page_full_screen)
        self.page.renderProcessTerminated.connect(lambda *_: self.page.load(QUrl(tv.TV_URL)))
        self.view.setPage(self.page)
        self.view.setContextMenuPolicy(Qt.NoContextMenu)
        self.setCentralWidget(self.view)

        self._build_menu()
        # Window shortcuts keep working while the menu bar is hidden in full screen.
        self._shortcut("F11", self.toggle_full_screen)
        self._shortcut("F5", self.go_home)
        self._shortcut("F1", self.show_help)
        # Off outside full screen, so Esc reaches YouTube as "back".
        self.escape = self._shortcut("Esc", lambda: self.set_full_screen(False))
        self.escape.setEnabled(False)
        self._apply_touch()
        app.styleHints().colorSchemeChanged.connect(
            lambda *_: self.theme_choice == "system" and theme.apply(app, "system"))

    def _shortcut(self, key, handler):
        shortcut = QShortcut(QKeySequence(key), self)
        shortcut.setContext(Qt.ApplicationShortcut)
        shortcut.activated.connect(handler)
        return shortcut

    def _choices(self, menu, labels, values, current, handler):
        group = QActionGroup(self)
        for label, value in zip(labels, values):
            action = QAction(label, self, checkable=True)
            action.setChecked(value == current)
            action.triggered.connect(lambda _=False, v=value: handler(v))
            group.addAction(action)
            menu.addAction(action)

    def _build_menu(self):
        account = self.menuBar().addMenu("&Account")
        account.addAction("Open the sign-in code page in my browser",
                          lambda: external.open_url(tv.SIGN_IN_URL))
        view = self.menuBar().addMenu("&View")
        view.addAction("Full screen\tF11", self.toggle_full_screen)
        view.addAction("Reload YouTube\tF5", self.go_home)
        view.addSeparator()
        self._choices(view, [t.title() + " theme" for t in theme.THEMES], theme.THEMES,
                      self.theme_choice, self.set_theme)
        self._choices(view.addMenu("Touch mode"), ("Automatic", "On", "Off"), touch.MODES,
                      self.touch_mode, self.set_touch_mode)
        help_menu = self.menuBar().addMenu("&Help")
        help_menu.addAction("Help\tF1", self.show_help)
        help_menu.addAction("About and privacy", self.about)

    def go_home(self):
        self.page.load(QUrl(tv.TV_URL))
        self.view.setFocus()

    def toggle_full_screen(self):
        self.set_full_screen(not self.isFullScreen())

    def set_full_screen(self, on):
        if on:
            self.showFullScreen()
        else:
            self.showNormal()
        self.menuBar().setVisible(not on)
        self.escape.setEnabled(on)
        self.view.setFocus()

    def _page_full_screen(self, request):
        request.accept()
        self.set_full_screen(request.toggleOn())

    def set_theme(self, choice):
        self.theme_choice = choice
        config.save_setting("theme", choice)
        theme.apply(self.app, choice)

    def set_touch_mode(self, mode):
        self.touch_mode = mode
        config.save_setting("touch", mode)
        self._apply_touch()
        if self.page.url().host():
            self.go_home()

    def _apply_touch(self):
        on = touch.enabled(self.touch_mode)
        self.app.setStyleSheet(theme.STYLE + (touch.STYLE if on else ""))
        scripts = self.page.scripts()
        scripts.clear()
        added = QWebEngineScript()
        added.setName("viewdeck")
        added.setSourceCode(tv.script(on))
        added.setInjectionPoint(QWebEngineScript.DocumentCreation)
        added.setWorldId(QWebEngineScript.MainWorld)
        scripts.insert(added)

    def show_help(self):
        HelpDialog(self).exec()

    def about(self):
        QMessageBox.about(self, f"About {APP_NAME}", (
            f"<b>{APP_NAME} {__version__}</b><br>© 2026 O'niel Cole. MIT License.<br>"
            "An independent app, not made or endorsed by YouTube or Google.<br><br>"
            "Shows YouTube's TV interface. You sign in with a code on Google's own "
            "page, so Viewdeck never sees your password. TV method adapted from "
            "VacuumTube (MIT, © shy).<br><br>"
            '<a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a><br>'
            '<a href="http://www.google.com/policies/privacy">Google Privacy Policy</a>'))
