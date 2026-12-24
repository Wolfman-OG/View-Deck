"""Regenerate docs/images using sample accounts."""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["VIEWDECK_HOME"] = tempfile.mkdtemp()
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from viewdeck import theme
from viewdeck.profiles import Profiles
from viewdeck.ui import MainWindow

app = QApplication(sys.argv)
app.setStyle("Fusion")
profiles = Profiles()
profiles.add("Sample home")
profiles.add("Sample work")
out = ROOT / "docs" / "images"
out.mkdir(parents=True, exist_ok=True)
window = MainWindow(app, profiles)
window.show()
for name, colors, mode in (("dark", "dark", "off"), ("light", "light", "off"),
                           ("touch", "dark", "on")):
    theme.apply(app, colors)
    window.set_touch_mode(mode)
    window.list.setCurrentRow(1)
    app.processEvents()
    window.grab().save(str(out / f"{name}.png"))
