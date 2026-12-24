"""Open a web address in the person's own browser."""
import os
import subprocess
import sys

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices


def clean_environment():
    """The packaged app changes LD_LIBRARY_PATH; other programs must not inherit it."""
    env = dict(os.environ)
    if getattr(sys, "frozen", False):
        original = env.pop("LD_LIBRARY_PATH_ORIG", None)
        env.pop("LD_LIBRARY_PATH", None)
        if original is not None:
            env["LD_LIBRARY_PATH"] = original
    return env


def open_url(url: str) -> None:
    if not url.startswith(("https://", "http://")):
        return
    if sys.platform.startswith("linux"):
        try:
            subprocess.Popen(["xdg-open", url], env=clean_environment())
            return
        except OSError:
            pass
    QDesktopServices.openUrl(QUrl(url))
