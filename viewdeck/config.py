"""Paths, settings and the Google OAuth client configuration."""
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


def parse_client(raw) -> dict:
    """Accept Google's downloaded client_secret JSON or a flat dictionary."""
    if not isinstance(raw, dict):
        raise ValueError("Not an OAuth client file.")
    raw = raw.get("installed", raw)
    if "web" in raw:
        raise ValueError("This is a Web client. Create a 'Desktop app' OAuth client instead.")
    if not raw.get("client_id"):
        raise ValueError("The file has no client_id.")
    return {"client_id": raw["client_id"], "client_secret": raw.get("client_secret", "")}


def load_client():
    """User-imported file first, then the one baked in at build time."""
    for path in (data_dir() / "client.json", Path(__file__).with_name("client_config.json")):
        try:
            return parse_client(read_json(path, None))
        except ValueError:
            continue
    return None


def import_client(source: str) -> None:
    client = parse_client(read_json(Path(source), None))
    write_json(data_dir() / "client.json", client)


def load_settings() -> dict:
    return read_json(data_dir() / "settings.json", {})


def save_setting(key: str, value) -> None:
    settings = load_settings()
    settings[key] = value
    write_json(data_dir() / "settings.json", settings)
