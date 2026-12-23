"""Draw the app icon and save it as PNG (Linux) and ICO (Windows)."""
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPolygonF

app = QGuiApplication([])
out = Path(__file__).resolve().parent.parent / "assets"
out.mkdir(exist_ok=True)

image = QImage(256, 256, QImage.Format_ARGB32)
image.fill(Qt.transparent)
painter = QPainter(image)
painter.setRenderHint(QPainter.Antialiasing)
painter.setPen(Qt.NoPen)
painter.setBrush(QColor("#2563eb"))
painter.drawRoundedRect(8, 8, 240, 240, 52, 52)
painter.setBrush(QColor("#ffffff"))
painter.drawRoundedRect(52, 68, 152, 100, 14, 14)
painter.drawRoundedRect(80, 184, 96, 14, 7, 7)
painter.setBrush(QColor("#2563eb"))
painter.drawPolygon(QPolygonF([QPointF(108, 92), QPointF(108, 144), QPointF(156, 118)]))
painter.end()

for name in ("viewdeck.png", "viewdeck.ico"):
    if not image.save(str(out / name)):
        raise SystemExit(f"Could not write {name}")
