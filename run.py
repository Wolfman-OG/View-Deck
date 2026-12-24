"""Entry point. Opens YouTube on start. `--smoke-test` only builds the window (CI)."""
import sys

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from viewdeck import APP_NAME, config, theme
from viewdeck.ui import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setDesktopFileName("viewdeck")
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon.fromTheme("viewdeck"))
    theme.apply(app, config.load_settings().get("theme", "system"))
    window = MainWindow(app)
    window.show()
    if "--smoke-test" in sys.argv:
        QTimer.singleShot(3000, app.quit)
    else:
        QTimer.singleShot(0, window.open_youtube)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
