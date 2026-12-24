"""The Viewdeck window: choose an account and open YouTube."""
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QActionGroup, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QHBoxLayout, QInputDialog, QLabel, QListWidget, QListWidgetItem, QMainWindow,
    QMessageBox, QPushButton, QVBoxLayout, QWidget)

from . import APP_NAME, __version__, browser, config, theme, touch
from .helpview import HelpDialog
from .profiles import GUEST, Profiles

NO_BROWSER = ("Viewdeck needs Chromium, Google Chrome or Microsoft Edge to show YouTube.\n\n"
              "On Linux Mint, install Chromium with:\n  sudo apt install chromium")


class MainWindow(QMainWindow):
    def __init__(self, app, profiles=None):
        super().__init__()
        self.app = app
        self.profiles = profiles or Profiles()
        settings = config.load_settings()
        self.theme_choice = settings.get("theme", "dark")
        self.touch_mode = settings.get("touch", "auto")
        self.setWindowTitle(APP_NAME)
        self.resize(560, 520)
        self._build_menu()
        self._build_layout()
        self._apply_touch()
        app.styleHints().colorSchemeChanged.connect(
            lambda *_: self.theme_choice == "system" and theme.apply(app, "system"))
        self.refresh()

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
        account.addAction("Add account…", self.add_account)
        account.addAction("Remove selected account", self.remove_account)
        view = self.menuBar().addMenu("&View")
        self._choices(view, [t.title() + " theme" for t in theme.THEMES], theme.THEMES,
                      self.theme_choice, self.set_theme)
        self._choices(view.addMenu("Touch mode"), ("Automatic", "On", "Off"), touch.MODES,
                      self.touch_mode, self.set_touch_mode)
        help_menu = self.menuBar().addMenu("&Help")
        help_menu.addAction("Help", self.show_help).setShortcut(QKeySequence("F1"))
        help_menu.addAction("About and privacy", self.about)

    def _build_layout(self):
        heading = QLabel("Who's watching?")
        heading.setObjectName("heading")
        self.list = QListWidget()
        self.list.itemClicked.connect(self.open_selected)
        for key in ("Return", "Enter"):
            shortcut = QShortcut(QKeySequence(key), self.list)
            shortcut.setContext(Qt.WidgetShortcut)
            shortcut.activated.connect(lambda: self.open_selected(self.list.currentItem()))
        add = QPushButton("Add account")
        add.clicked.connect(self.add_account)
        self.remove_button = QPushButton("Remove")
        self.remove_button.clicked.connect(self.remove_account)
        self.list.currentItemChanged.connect(
            lambda item, _: self.remove_button.setEnabled(
                bool(item) and item.data(Qt.UserRole) != GUEST["id"]))
        buttons = QHBoxLayout()
        buttons.addWidget(add)
        buttons.addWidget(self.remove_button)
        buttons.addStretch(1)
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(heading)
        layout.addWidget(self.list, 1)
        layout.addLayout(buttons)
        self.setCentralWidget(central)

    def refresh(self):
        self.list.clear()
        for profile in self.profiles.all():
            item = QListWidgetItem(profile["name"])
            item.setData(Qt.UserRole, profile["id"])
            item.setSizeHint(QSize(0, 56))
            self.list.addItem(item)
            if profile["id"] == self.profiles.active_id:
                self.list.setCurrentItem(item)
        self.list.setFocus()

    def open_selected(self, item):
        if item:
            self.profiles.switch(item.data(Qt.UserRole))
            self.open_youtube()

    def open_youtube(self):
        path = browser.find_browser()
        if not path:
            QMessageBox.warning(self, APP_NAME, NO_BROWSER)
            return False
        profile_id = self.profiles.active_id
        dark = theme.resolve(self.theme_choice, self.app) == "dark"
        try:
            browser.launch(path, self.profiles.folder(profile_id), dark)
        except OSError as exc:
            QMessageBox.warning(self, APP_NAME, f"Could not start the browser:\n{exc}")
            return False
        self.statusBar().showMessage(
            f"Opened YouTube as {self.profiles.get(profile_id)['name']}.", 5000)
        return True

    def add_account(self):
        name, accepted = QInputDialog.getText(
            self, "Add account",
            "Name this account, then click Sign in on the YouTube window that opens:")
        if not accepted or not name.strip():
            return
        self.profiles.add(name)
        self.refresh()
        self.open_youtube()

    def remove_account(self):
        item = self.list.currentItem()
        if not item or item.data(Qt.UserRole) == GUEST["id"]:
            return
        question = (f"Remove {item.text()} from this computer? Close its YouTube window "
                    "first. You will need to sign in again to use it.")
        if QMessageBox.question(self, APP_NAME, question) != QMessageBox.Yes:
            return
        try:
            self.profiles.remove(item.data(Qt.UserRole))
        except OSError:
            QMessageBox.warning(self, APP_NAME, "Close that account's YouTube window and retry.")
        self.refresh()

    def set_theme(self, choice):
        self.theme_choice = choice
        config.save_setting("theme", choice)
        theme.apply(self.app, choice)

    def set_touch_mode(self, mode):
        self.touch_mode = mode
        config.save_setting("touch", mode)
        self._apply_touch()

    def _apply_touch(self):
        on = touch.enabled(self.touch_mode)
        self.app.setStyleSheet(theme.STYLE + (touch.STYLE if on else ""))
        touch.set_scrolling(self.list, on)

    def show_help(self):
        HelpDialog(self).exec()

    def about(self):
        QMessageBox.about(self, f"About {APP_NAME}", (
            f"<b>{APP_NAME} {__version__}</b><br>© 2026 O'niel Cole. MIT License.<br>"
            "An independent app, not made or endorsed by YouTube or Google.<br><br>"
            "YouTube opens in your installed browser with a separate profile per account. "
            "Viewdeck never sees your password.<br><br>"
            '<a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a><br>'
            '<a href="http://www.google.com/policies/privacy">Google Privacy Policy</a>'))
