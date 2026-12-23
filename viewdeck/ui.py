"""Main window."""
import threading
import time
from urllib.parse import quote_plus

import requests
from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtGui import (
    QAction, QActionGroup, QDesktopServices, QIcon, QKeySequence, QPixmap, QShortcut)
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QProgressDialog, QPushButton,
    QSplitter, QStackedWidget, QVBoxLayout, QWidget)

from . import APP_NAME, __version__, auth, config, theme, touch, workers
from .accounts import AccountStore
from .api import ApiError, YouTube
from .helpview import HelpDialog
from .player import Player
from .web import YouTubeSite

TERMS = "https://www.youtube.com/t/terms"
PRIVACY = "http://www.google.com/policies/privacy"
PERMISSIONS = "https://security.google.com/settings/security/permissions"
SECTIONS = ("Subscriptions", "Playlists", "Liked videos", "Popular")


def link(url, text):
    return f'<a href="{url}">{text}</a>'


class MainWindow(QMainWindow):
    def __init__(self, app, store=None):
        super().__init__()
        self.app = app
        self.store = store or AccountStore()
        self.theme_choice = config.load_settings().get("theme", "dark")
        self.generation = 0      # discards results that arrive after navigation
        self.loader = None       # loader(page_token) -> (items, next_token)
        self.next_token = None
        self.history = []
        self.view_id = 0         # changes whenever the list is cleared
        self.touch_mode = config.load_settings().get("touch", "auto")
        self.last_opened = (None, 0.0)
        self.full_view = None    # the web view that is filling the screen
        self.setWindowTitle(APP_NAME)
        self.resize(1200, 720)
        self._build_menu()
        self._build_layout()
        self._apply_touch()
        app.styleHints().colorSchemeChanged.connect(
            lambda *_: self.theme_choice == "system" and theme.apply(app, "system"))
        for view in (self.site, self.player):
            view.page().fullScreenRequested.connect(
                lambda request, v=view: self._page_full_screen(request, v))
        # Enabled only in full screen, so Esc behaves normally the rest of the time.
        self.escape = QShortcut(QKeySequence(Qt.Key_Escape), self)
        self.escape.setContext(Qt.ApplicationShortcut)
        self.escape.setEnabled(False)
        self.escape.activated.connect(self.leave_full_screen)
        self._refresh_accounts()
        self.show_site()
        self.site.home()

    # ---- layout ---------------------------------------------------------
    def _build_menu(self):
        account = self.menuBar().addMenu("&Account")
        account.addAction("Add account…", self.add_account)
        account.addAction("Sign out of current account", self.remove_account)
        account.addSeparator()
        account.addAction("Import OAuth client file…", self.import_client)

        view = self.menuBar().addMenu("&View")
        action = view.addAction("Full screen", self.toggle_full_screen)
        action.setShortcut(QKeySequence("F11"))
        self.addAction(action)  # keeps F11 working while the menu bar is hidden
        view.addSeparator()
        group = QActionGroup(self)
        for name in theme.THEMES:
            action = QAction(name.title() + " theme", self, checkable=True)
            action.setChecked(name == self.theme_choice)
            action.triggered.connect(lambda _=False, n=name: self.set_theme(n))
            group.addAction(action)
            view.addAction(action)

        view.addSeparator()
        touch_menu = view.addMenu("Touch mode")
        touch_group = QActionGroup(self)
        for mode, label in zip(touch.MODES, ("Automatic", "On", "Off")):
            action = QAction(label, self, checkable=True)
            action.setChecked(mode == self.touch_mode)
            action.triggered.connect(lambda _=False, m=mode: self.set_touch_mode(m))
            touch_group.addAction(action)
            touch_menu.addAction(action)

        help_menu = self.menuBar().addMenu("&Help")
        action = help_menu.addAction("Help", self.show_help)
        action.setShortcut(QKeySequence("F1"))
        help_menu.addAction("About and privacy", self.about)

    def _build_layout(self):
        self.account_box = QComboBox()
        self.account_box.setMinimumWidth(220)
        self.account_box.activated.connect(self._account_chosen)
        add = QPushButton("Add account")
        add.clicked.connect(self.add_account)
        self.search_box = QLineEdit(placeholderText="Search videos")
        self.search_box.returnPressed.connect(self.search)
        self.site_button = QPushButton("YouTube", checkable=True)
        self.site_button.clicked.connect(self.show_site)
        self.library_button = QPushButton("My library", checkable=True)
        self.library_button.clicked.connect(self.show_library)
        site_back = QPushButton("\u2190")
        site_back.setToolTip("Back")
        home = QPushButton("Home")
        full = QPushButton("Full screen")
        full.clicked.connect(self.toggle_full_screen)
        self.top_bar = QWidget()
        top = QHBoxLayout(self.top_bar)
        top.setContentsMargins(0, 0, 0, 0)
        for widget in (self.site_button, self.library_button, site_back, home):
            top.addWidget(widget)
        top.addStretch(1)
        top.addWidget(self.account_box)
        top.addWidget(add)
        top.addWidget(full)
        self.browser_buttons = (site_back, home)

        self.nav = QListWidget()
        self.nav.addItems(SECTIONS)
        self.nav.setMaximumWidth(190)
        self.nav.itemClicked.connect(lambda i: self.open_section(i.text()))

        self.back = QPushButton("Back")
        self.back.clicked.connect(self.go_back)
        self.heading = QLabel()
        self.heading.setObjectName("heading")
        self.results = QListWidget()
        self.results.setIconSize(QSize(208, 117))
        self.results.setWordWrap(True)
        self.results.setSpacing(2)
        # Not itemActivated as well: a double-click or double-tap would open twice.
        self.results.itemClicked.connect(self.open_item)
        for view, handler in ((self.results, self.open_item),
                              (self.nav, lambda i: self.open_section(i.text()))):
            for key in ("Return", "Enter"):
                shortcut = QShortcut(QKeySequence(key), view)
                shortcut.setContext(Qt.WidgetShortcut)
                shortcut.activated.connect(
                    lambda v=view, h=handler: v.currentItem() and h(v.currentItem()))
        self.more = QPushButton("Load more")
        self.more.clicked.connect(self.load_more)
        middle = self.middle = QWidget()
        column = QVBoxLayout(middle)
        column.setContentsMargins(0, 0, 0, 0)
        column.addWidget(self.search_box)
        row = QHBoxLayout()
        row.addWidget(self.back)
        row.addWidget(self.heading, 1)
        column.addLayout(row)
        column.addWidget(self.results, 1)
        column.addWidget(self.more)

        self.player = Player()
        self.now_playing = QLabel(wordWrap=True)
        # Room for two lines, so the player does not squeeze the title off screen.
        self.now_playing.setMinimumHeight(self.now_playing.fontMetrics().lineSpacing() * 2 + 4)
        right = QWidget()
        column = QVBoxLayout(right)
        column.setContentsMargins(0, 0, 0, 0)
        column.addWidget(self.player, 1)
        column.addWidget(self.now_playing)

        split = self.split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)
        for widget in (self.nav, middle, right):
            split.addWidget(widget)
        split.setSizes([170, 480, 600])
        split.setStretchFactor(2, 1)

        legal = self.legal = QLabel("Uses YouTube API Services · " + link(TERMS, "YouTube Terms") + " · "
                       + link(PRIVACY, "Google Privacy Policy"))
        legal.setOpenExternalLinks(True)

        self.site = YouTubeSite()
        self.site.signin_requested.connect(self.signin_from_site)
        site_back.clicked.connect(self.site.back)
        home.clicked.connect(self.site.home)
        self.pages = QStackedWidget()
        self.pages.addWidget(self.site)
        self.pages.addWidget(split)

        central = QWidget()
        layout = self.central_layout = QVBoxLayout(central)
        layout.addWidget(self.top_bar)
        layout.addWidget(self.pages, 1)
        layout.addWidget(legal)
        self.setCentralWidget(central)

    # ---- pages and full screen ------------------------------------------------
    def show_site(self):
        self.player.stop()
        self.pages.setCurrentWidget(self.site)
        self._mark_page()

    def show_library(self):
        if not self.store.active:
            self._mark_page()
            self.add_account()
            return
        self.site.page().runJavaScript(
            "document.querySelectorAll('video').forEach(v => v.pause())")
        self.pages.setCurrentIndex(1)
        self._mark_page()
        if self.loader is None:
            self.nav.setCurrentRow(0)
            self.open_section(SECTIONS[0])

    def _mark_page(self):
        on_site = self.pages.currentWidget() is self.site
        self.site_button.setChecked(on_site)
        self.library_button.setChecked(not on_site)
        for button in self.browser_buttons:
            button.setVisible(on_site)

    def signin_from_site(self):
        answer = QMessageBox.question(self, APP_NAME, (
            "Google does not allow sign-in inside this window. Add your account through "
            "your web browser instead? It appears under My library."))
        if answer == QMessageBox.Yes:
            self.add_account()

    def toggle_full_screen(self):
        if self.full_view:
            self.leave_full_screen()
        else:
            self.enter_full_screen(self.pages.currentWidget() is self.site
                                   and self.site or self.player)

    def enter_full_screen(self, view):
        if self.full_view:
            return
        self.full_view = view
        self.escape.setEnabled(True)
        self.was_maximized = self.isMaximized()
        for widget in (self.menuBar(), self.top_bar, self.legal, self.nav, self.middle,
                       self.now_playing, self.statusBar()):
            widget.hide()
        self.central_layout.setContentsMargins(0, 0, 0, 0)
        self.showFullScreen()

    def leave_full_screen(self):
        view, self.full_view = self.full_view, None
        if not view:
            return
        self.escape.setEnabled(False)
        view.page().triggerAction(QWebEnginePage.ExitFullScreen)
        for widget in (self.menuBar(), self.top_bar, self.legal, self.nav, self.middle,
                       self.now_playing):
            widget.show()
        self.central_layout.setContentsMargins(9, 9, 9, 9)
        self.showMaximized() if self.was_maximized else self.showNormal()

    def _page_full_screen(self, request, view):
        request.accept()
        if request.toggleOn():
            self.enter_full_screen(view)
        else:
            self.leave_full_screen()

    # ---- touch -------------------------------------------------------------
    def set_touch_mode(self, mode):
        self.touch_mode = mode
        config.save_setting("touch", mode)
        self._apply_touch()

    def _apply_touch(self):
        on = self.touched = touch.enabled(self.touch_mode)
        self.app.setStyleSheet(theme.STYLE + (touch.STYLE if on else ""))
        self.split.setHandleWidth(18 if on else 5)
        for view in (self.nav, self.results):
            touch.set_scrolling(view, on)
        touch.set_row_height(self.nav, 52 if on else None)
        self.nav.setMaximumWidth(220 if on else 190)

    # ---- settings and about ----------------------------------------------
    def set_theme(self, choice):
        self.theme_choice = choice
        config.save_setting("theme", choice)
        theme.apply(self.app, choice)

    def show_help(self):
        HelpDialog(self).exec()

    def about(self):
        QMessageBox.about(self, f"About {APP_NAME}", (
            f"<b>{APP_NAME} {__version__}</b><br>"
            "© 2026 O'niel Cole. MIT License.<br>"
            "An independent app, not made or endorsed by YouTube or Google.<br><br>"
            "It uses YouTube API Services with read-only access. Sign-in tokens are kept in "
            "your system keyring. No data is sent to the developer.<br><br>"
            f"{link(TERMS, 'YouTube Terms of Service')}<br>"
            f"{link(PRIVACY, 'Google Privacy Policy')}<br>"
            f"{link(PERMISSIONS, 'Revoke access in your Google account')}"))

    def import_client(self):
        path, _ = QFileDialog.getOpenFileName(self, "OAuth client file", "", "JSON (*.json)")
        if path:
            try:
                config.import_client(path)
                self.statusBar().showMessage("OAuth client imported.", 5000)
            except (ValueError, OSError) as exc:
                QMessageBox.warning(self, APP_NAME, str(exc))

    # ---- accounts ---------------------------------------------------------
    def add_account(self):
        client = config.load_client()
        if not client:
            QMessageBox.information(self, APP_NAME, (
                "Accounts are not set up in this build yet. You can keep watching without "
                "one.\n\nTo enable accounts, use Account → Import OAuth client file "
                "(see the README)."))
            return
        consent = QMessageBox(self)
        consent.setWindowTitle("Sign in with Google")
        consent.setTextFormat(Qt.RichText)
        consent.setText(
            "Your browser will open. By continuing you agree to the "
            f"{link(TERMS, 'YouTube Terms of Service')} and accept that data is handled under "
            f"the {link(PRIVACY, 'Google Privacy Policy')}.")
        consent.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
        if consent.exec() != QMessageBox.Ok:
            return
        cancelled = threading.Event()
        waiting = QProgressDialog("Finish signing in using your browser…", "Cancel", 0, 0, self)
        waiting.setWindowTitle(APP_NAME)
        waiting.setWindowModality(Qt.WindowModal)
        waiting.canceled.connect(cancelled.set)
        waiting.show()

        def done(result, error):
            waiting.canceled.disconnect(cancelled.set)  # close() emits canceled
            waiting.close()
            if error:
                if not cancelled.is_set():
                    QMessageBox.warning(self, "Sign-in failed", str(error))
                return
            try:
                self.store.add(*result)
            except Exception as exc:  # no usable keyring
                QMessageBox.critical(self, "Could not save sign-in",
                                     f"The system keyring is unavailable:\n{exc}")
                return
            self._refresh_accounts()
            self.show_library()

        workers.run(lambda: auth.sign_in(client, cancelled), done)

    def remove_account(self):
        account = self.store.active
        if not account:
            return
        question = f"Sign out {account['email']} and revoke this app's access?"
        if QMessageBox.question(self, APP_NAME, question) != QMessageBox.Yes:
            return

        def done(revoked, error):
            if error:
                QMessageBox.warning(self, APP_NAME, str(error))
            elif not revoked:
                QMessageBox.warning(self, APP_NAME, (
                    "Signed out here, but Google could not be reached to revoke access. "
                    f"Revoke it at {PERMISSIONS}"))
            self._refresh_accounts()

        self._reset_view()
        workers.run(lambda: self.store.remove(account["id"]), done)

    def _account_chosen(self, index):
        account_id = self.account_box.itemData(index)
        if account_id and account_id != self.store.active_id:
            self.store.switch(account_id)
            self._refresh_accounts()

    def _refresh_accounts(self):
        self.account_box.clear()
        for account in self.store.accounts:
            self.account_box.addItem(f"{account['name']} ({account['email']})", account["id"])
        self.account_box.setCurrentIndex(self.account_box.findData(self.store.active_id))
        self.account_box.setVisible(bool(self.store.accounts))
        self._reset_view()
        if not self.store.active:
            self.show_site()
        elif self.pages.currentIndex() == 1:
            self.nav.setCurrentRow(0)
            self.open_section(SECTIONS[0])

    # ---- browsing ----------------------------------------------------------
    def _reset_view(self):
        """Clear everything belonging to the previous account."""
        self.generation += 1
        self.view_id += 1
        self.loader, self.next_token, self.history = None, None, []
        self.results.clear()
        self.heading.clear()
        self.now_playing.clear()
        self.player.stop()
        self.back.setVisible(False)
        self.more.setVisible(False)

    def _api(self):
        client = config.load_client()
        account_id = self.store.active_id
        if not client or not account_id:
            return None
        return YouTube(lambda force: self.store.access_token(client, account_id, force))

    def open_section(self, name):
        api = self._api()
        if not api:
            return
        loader = {"Subscriptions": api.subscriptions, "Playlists": api.playlists,
                  "Liked videos": api.liked, "Popular": api.popular}[name]
        self.history = []
        self.show_list(name, loader)

    def search(self):
        query = self.search_box.text().strip()
        api = self._api()
        if query and api:
            self.history = []
            self.nav.clearSelection()
            self.show_list(f"Search: {query}", lambda page: api.search(query, page), query=query)

    def show_list(self, title, loader, query=None):
        self.title, self.loader, self.query = title, loader, query
        self.next_token = None
        self.view_id += 1
        self.results.clear()
        self.back.setVisible(bool(self.history))
        self._load(None)

    def load_more(self):
        self._load(self.next_token)

    def _load(self, page):
        self.generation += 1
        generation, loader = self.generation, self.loader
        self.heading.setText(self.title + " — loading…")
        self.more.setVisible(False)

        def done(result, error):
            if generation != self.generation:
                return
            self.heading.setText(self.title)
            if error:
                self._show_error(error)
                return
            items, self.next_token = result
            for item in items:
                self._add_row(item)
            if not self.results.count():
                self.heading.setText(self.title + " — nothing here")
            self.more.setVisible(bool(self.next_token))

        workers.run(lambda: loader(page), done)

    def _show_error(self, error):
        if isinstance(error, ApiError) and error.quota and self.query:
            answer = QMessageBox.question(self, APP_NAME, (
                "The app's daily search limit is used up. Search on youtube.com instead?"))
            if answer == QMessageBox.Yes:
                QDesktopServices.openUrl(QUrl(
                    "https://www.youtube.com/results?search_query=" + quote_plus(self.query)))
            return
        self.heading.setText(self.title + " — failed")
        QMessageBox.warning(self, APP_NAME, str(error))

    def _add_row(self, item):
        row = QListWidgetItem(f"{item['title']}\n{item['subtitle']}")
        row.setData(Qt.UserRole, item)
        row.setToolTip(item["title"])
        row.setSizeHint(QSize(0, 100))
        self.results.addItem(row)
        if item["thumb"]:
            self._load_thumbnail(row, item["thumb"])

    def _load_thumbnail(self, row, url):
        view = self.view_id

        def fetch():
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            return response.content

        def done(data, error):
            # Rows are destroyed when the view changes, so check before touching one.
            if error or view != self.view_id:
                return
            pixmap = QPixmap()
            if pixmap.loadFromData(data):
                row.setIcon(QIcon(pixmap))

        workers.run(fetch, done)

    def open_item(self, row):
        item = row.data(Qt.UserRole)
        last, when = self.last_opened
        if item["id"] == last and time.monotonic() - when < 0.6:
            return  # second half of a double-click or double-tap
        self.last_opened = (item["id"], time.monotonic())
        api = self._api()
        if not api:
            return
        if item["kind"] == "video":
            self.now_playing.setText(f"{item['title']}\n{item['subtitle']}")
            self.player.play(item["id"])
            return
        method = api.channel_videos if item["kind"] == "channel" else api.playlist_videos
        self.history.append((self.title, self.loader, self.query))
        ident = item["id"]
        self.show_list(item["title"], lambda page: method(ident, page))

    def go_back(self):
        if self.history:
            title, loader, query = self.history.pop()
            self.show_list(title, loader, query)
