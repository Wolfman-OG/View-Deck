"""Shows HELP.md, with its screenshots, inside the app."""
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QImage, QTextDocument
from PySide6.QtWidgets import QDialog, QTextBrowser, QVBoxLayout

ROOT = Path(__file__).resolve().parent.parent  # also correct inside PyInstaller
IMAGE_WIDTH = 700


class _Browser(QTextBrowser):
    def loadResource(self, kind, name):
        if kind == int(QTextDocument.ResourceType.ImageResource.value):
            path = name.toLocalFile() if name.isLocalFile() else str(ROOT / name.path())
            image = QImage(path)
            if image.width() > IMAGE_WIDTH:
                image = image.scaledToWidth(IMAGE_WIDTH, Qt.SmoothTransformation)
            return image
        return super().loadResource(kind, name)


class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Viewdeck help")
        self.resize(780, 620)
        self.browser = _Browser()
        self.browser.setOpenExternalLinks(True)
        self.browser.document().setBaseUrl(QUrl.fromLocalFile(str(ROOT) + "/"))
        try:
            self.browser.setMarkdown((ROOT / "HELP.md").read_text(encoding="utf-8"))
        except OSError:
            self.browser.setPlainText("The help file is missing from this installation.")
        QVBoxLayout(self).addWidget(self.browser)
