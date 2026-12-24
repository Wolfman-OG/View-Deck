"""Paths and settings."""
import json
import os
import sys
from pathlib import Path

from . import APP_NAME


def data_dir() -> Path:
    override = os.environ.get("VIEWDECK_HOME")
    if override:
        base = Path(override)
    elif sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home())) / APP_NAME
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "viewdeck"
    base.mkdir(parents=True, exist_ok=True)
    return base


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def write_json(path: Path, value) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2), encoding="utf-8")
    tmp.replace(path)


def load_settings() -> dict:
    return read_json(data_dir() / "settings.json", {})


def save_setting(key: str, value) -> None:
    settings = load_settings()
    settings[key] = value
    write_json(data_dir() / "settings.json", settings)
