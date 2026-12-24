"""Find an installed Chromium-based browser and open YouTube in an app window."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

URL = "https://www.youtube.com/"
LINUX_NAMES = ("chromium", "google-chrome-stable", "google-chrome",
               "microsoft-edge-stable", "microsoft-edge", "brave-browser", "chromium-browser")
WINDOWS_PATHS = (r"Google\Chrome\Application\chrome.exe",
                 r"Microsoft\Edge\Application\msedge.exe")


def find_browser():
    if sys.platform == "win32":
        for variable in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            for relative in WINDOWS_PATHS:
                path = Path(os.environ.get(variable, "")) / relative
                if os.environ.get(variable) and path.is_file():
                    return str(path)
        return None
    return next((path for path in map(shutil.which, LINUX_NAMES) if path), None)


def command(browser, folder, dark, url=URL):
    args = [browser, f"--user-data-dir={folder}", f"--app={url}",
            "--no-first-run", "--no-default-browser-check",
            # Arrow keys move between videos and buttons, like a TV remote.
            "--enable-spatial-navigation", "--start-maximized", "--class=viewdeck-youtube"]
    if dark:
        args.append("--force-dark-mode")
    return args


def clean_environment():
    """The packaged app changes LD_LIBRARY_PATH; the browser must not inherit that."""
    env = dict(os.environ)
    if getattr(sys, "frozen", False) and sys.platform != "win32":
        original = env.pop("LD_LIBRARY_PATH_ORIG", None)
        if original is None:
            env.pop("LD_LIBRARY_PATH", None)
        else:
            env["LD_LIBRARY_PATH"] = original
    return env


def launch(browser, folder, dark):
    folder.mkdir(parents=True, exist_ok=True)
    return subprocess.Popen(command(browser, folder, dark), env=clean_environment(),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
