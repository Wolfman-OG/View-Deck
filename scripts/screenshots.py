"""Regenerate docs/images using sample data (no Google account or network)."""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["VIEWDECK_HOME"] = tempfile.mkdtemp()
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QBuffer, QByteArray, QPoint, Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication, QMenu

from viewdeck import theme, ui, web

# A stand-in page: screenshots must not depend on the network.
web.HOME = "data:text/html,<body style='background:%230f0f0f;color:white'><h2>youtube.com loads here</h2>"

OUT = ROOT / "docs" / "images"
TITLES = ["Sample: Python basics", "Sample: Desk setup tour", "Sample: Cooking at home",
          "Sample: Mountain trail walk", "Sample: Guitar practice", "Sample: Night sky"]
COLORS = ["#2563eb", "#0f766e", "#b45309", "#4d7c0f", "#7c3aed", "#1e293b"]


class Store:
    accounts = [{"id": "1", "name": "Sample User", "email": "sample@example.com"},
                {"id": "2", "name": "Work", "email": "work@example.com"}]
    active_id = "1"
    active = None  # keeps the window from calling the API on start


def thumbnail(color):
    image = QImage(320, 180, QImage.Format_RGB32)
    image.fill(QColor(color))
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QBuffer.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(data)


class Reply:
    def __init__(self, url):
        self.content = thumbnail(url)

    def raise_for_status(self):
        pass


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    ui.requests.get = lambda url, timeout=0: Reply(url)
    OUT.mkdir(parents=True, exist_ok=True)
    window = ui.MainWindow(app, Store())
    window.resize(1100, 660)
    window.show()
    window.pages.setCurrentIndex(1)
    window._mark_page()
    items = [{"kind": "video", "id": f"sample0000{i}", "title": title,
              "subtitle": "Sample channel", "thumb": COLORS[i]}
             for i, title in enumerate(TITLES)]
    shots = [("light", "light", "off"), ("dark", "dark", "off"), ("touch", "dark", "on")]

    def next_shot():
        if not shots:
            menu = next(m for m in window.findChildren(QMenu) if m.title() == "&View")
            menu.popup(QPoint(0, 0))
            app.processEvents()
            menu.grab().save(str(OUT / "view-menu.png"))
            app.quit()
            return
        name, colors, mode = shots.pop(0)
        theme.apply(app, colors)
        window.set_touch_mode(mode)
        window.title, window.query = "Liked videos", None
        window.nav.setCurrentRow(2)
        window.show_list("Liked videos", lambda page: (items, "next"))

        def grab():
            window.results.setCurrentRow(-1)
            window.results.clearSelection()
            window.results.clearFocus()
            window.search_box.setFocus(Qt.OtherFocusReason)
            window.grab().save(str(OUT / f"{name}.png"))
            next_shot()

        QTimer.singleShot(1200, grab)

    QTimer.singleShot(300, next_shot)
    app.exec()


if __name__ == "__main__":
    main()
