"""Entry point. Opens YouTube on start.

`--smoke-test` (used by CI) checks that the web engine runs and presents itself as
a TV, without going online. Exit code 0 means it passed.
"""
import sys

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from viewdeck import APP_NAME, config, theme, tv
from viewdeck.ui import MainWindow

PROBE = "navigator.userAgent + '|' + typeof Object.getOwnPropertyDescriptor(window, 'environment')"


def smoke_test(app, window):
    def checked(result):
        print("smoke test:", result)
        app.exit(0 if result and "Cobalt" in result and result.endswith("|object") else 1)

    window.page.loadFinished.connect(lambda _: window.page.runJavaScript(PROBE, 0, checked))
    window.page.setHtml("<p>test</p>", QUrl(tv.TV_URL))
    QTimer.singleShot(60000, lambda: app.exit(2))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setDesktopFileName("viewdeck")
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon.fromTheme("viewdeck"))
    theme.apply(app, config.load_settings().get("theme", "dark"))
    window = MainWindow(app)
    window.show()
    if "--smoke-test" in sys.argv:
        smoke_test(app, window)
    else:
        window.go_home()
    code = app.exec()
    window.page.deleteLater()  # the page must go before its profile
    app.processEvents()
    return code


if __name__ == "__main__":
    sys.exit(main())
