"""How Viewdeck presents itself to youtube.com/tv, and what it adds to the page.

The TV interface only loads for TV apps, so Viewdeck identifies as one, using the
method of VacuumTube (https://github.com/shy1132/VacuumTube, MIT, (c) shy).
YouTube can change or block this at any time.
"""
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

from . import APP_NAME, __version__

TV_URL = "https://www.youtube.com/tv"
SIGN_IN_URL = "https://yt.be/activate"
COBALT = "27.lts.3.1040976-gold"
V8 = "13.8.258.54"
STARBOARD = 18
PAGE_HOSTS = ("youtube.com", "accounts.google.com", "consent.google.com",
              "youtube-nocookie.com")
SCRIPT = Path(__file__).with_name("tv.js")


def user_agent(platform=sys.platform) -> str:
    if platform == "win32":
        os_name, model = "Windows NT 10.0; Win64; x64", "Windows"
    else:
        os_name, model = "X11; Linux x86_64", "Linux"
    return (f"Mozilla/5.0 ({os_name}) Cobalt/{COBALT} (unlike Gecko) v8/{V8}-jit gles "
            f"Starboard/{STARBOARD}, {APP_NAME}_DESKTOP_x8664_{time.localtime().tm_year}/"
            f"{__version__} ({APP_NAME}, {model}) viewdeck/{__version__}")


def allowed_in_window(url: str) -> bool:
    """Other sites open in the system browser, not inside the app."""
    parts = urlsplit(url)
    if parts.scheme in ("about", "data", "blob"):
        return True
    host = parts.hostname or ""
    return parts.scheme == "https" and any(
        host == name or host.endswith("." + name) for name in PAGE_HOSTS)


def script(touch: bool) -> str:
    options = json.dumps({"touch": bool(touch)})
    return SCRIPT.read_text(encoding="utf-8").replace("__OPTIONS__", options)
