"""The official YouTube embedded player, identified as required by the API terms."""
import re

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtWebEngineWidgets import QWebEngineView

from . import APP_ID

ORIGIN = f"https://{APP_ID}"
_VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def player_html(video_id: str) -> str:
    if not _VIDEO_ID.match(video_id):
        raise ValueError("Invalid video id")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="referrer" content="strict-origin-when-cross-origin">
<style>html,body,iframe{{margin:0;border:0;width:100%;height:100%;background:#000;overflow:hidden}}</style>
</head><body><iframe
 src="https://www.youtube.com/embed/{video_id}?autoplay=1&origin={ORIGIN}"
 referrerpolicy="strict-origin-when-cross-origin"
 allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
</body></html>"""


class _ExternalPage(QWebEnginePage):
    """Throwaway page that hands pop-up links to the system browser."""

    def acceptNavigationRequest(self, url, nav_type, is_main_frame):
        QDesktopServices.openUrl(url)
        self.deleteLater()
        return False


class Player(QWebEngineView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(480, 270)
        page = self.page()
        page.setBackgroundColor(Qt.black)
        page.settings().setAttribute(page.settings().WebAttribute.FullScreenSupportEnabled, True)
        page.settings().setAttribute(
            page.settings().WebAttribute.PlaybackRequiresUserGesture, False)
        self.stop()

    def createWindow(self, window_type):
        return _ExternalPage(self)

    def play(self, video_id):
        self.setHtml(player_html(video_id), QUrl(ORIGIN + "/"))

    def stop(self):
        self.setHtml("<body style='background:#000'></body>")
