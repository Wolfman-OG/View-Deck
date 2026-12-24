"""Regenerate docs/images. A placeholder stands in for YouTube's screen."""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["VIEWDECK_HOME"] = tempfile.mkdtemp()
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QUrl
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from viewdeck import theme, tv
from viewdeck.ui import MainWindow

PAGE = """<body style="margin:0;height:100vh;background:#0f0f0f;color:#aaa;display:flex;
align-items:center;justify-content:center;font:28px sans-serif">
Placeholder: YouTube's TV screen appears here</body>"""

app = QApplication(sys.argv)
app.setStyle("Fusion")
out = ROOT / "docs" / "images"
out.mkdir(parents=True, exist_ok=True)
window = MainWindow(app)
window.show()
for name, colors, mode in (("dark", "dark", "off"), ("light", "light", "off"),
                           ("touch", "dark", "on")):
    theme.apply(app, colors)
    window.set_touch_mode(mode)
    window.page.setHtml(PAGE, QUrl(tv.TV_URL))
    QTest.qWait(2000)
    window.grab().save(str(out / f"{name}.png"))
window.page.deleteLater()
app.processEvents()
