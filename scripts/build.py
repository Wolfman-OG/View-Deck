"""Bundle the app with PyInstaller. Bakes in the OAuth client if the env vars are set."""
import json
import os
import sys
from pathlib import Path

import PyInstaller.__main__

root = Path(__file__).resolve().parent.parent
os.chdir(root)
client_file = root / "viewdeck" / "client_config.json"
if os.environ.get("GOOGLE_CLIENT_ID"):
    client_file.write_text(json.dumps({
        "client_id": os.environ["GOOGLE_CLIENT_ID"],
        "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET", ""),
    }), encoding="utf-8")

args = ["run.py", "--name=Viewdeck", "--onedir", "--windowed", "--noconfirm", "--clean",
        "--collect-all=keyring", "--copy-metadata=keyring"]
for source, target in (("HELP.md", "."), ("LICENSE", "."), ("THIRD_PARTY.md", "."),
                       ("docs/images", "docs/images")):
    args.append(f"--add-data={root / source}{os.pathsep}{target}")
if sys.platform == "win32":
    args.append("--icon=assets/viewdeck.ico")
else:
    args.append("--collect-all=secretstorage")
if client_file.exists():
    args.append(f"--add-data={client_file}{os.pathsep}viewdeck")
PyInstaller.__main__.run(args)
