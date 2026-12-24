"""Bundle the app with PyInstaller."""
import os
import sys
from pathlib import Path

import PyInstaller.__main__

root = Path(__file__).resolve().parent.parent
os.chdir(root)
args = ["run.py", "--name=Viewdeck", "--onedir", "--windowed", "--noconfirm", "--clean"]
for source, target in (("HELP.md", "."), ("LICENSE", "."), ("THIRD_PARTY.md", "."),
                       ("docs/images", "docs/images"),
                       ("viewdeck/tv.js", "viewdeck")):
    args.append(f"--add-data={root / source}{os.pathsep}{target}")
if sys.platform == "win32":
    args.append("--icon=assets/viewdeck.ico")
PyInstaller.__main__.run(args)
