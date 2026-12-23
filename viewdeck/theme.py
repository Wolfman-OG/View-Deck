"""Light, dark and follow-the-system themes."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

THEMES = ("system", "light", "dark")

_COLORS = {
    #          window     base       text       button     highlight
    "light": ("#f4f4f5", "#ffffff", "#18181b", "#e4e4e7", "#2563eb"),
    "dark":  ("#18181b", "#232327", "#f4f4f5", "#2f2f35", "#3b82f6"),
}


def resolve(choice, app):
    if choice in _COLORS:
        return choice
    return "dark" if app.styleHints().colorScheme() == Qt.ColorScheme.Dark else "light"


def apply(app, choice):
    window, base, text, button, highlight = map(QColor, _COLORS[resolve(choice, app)])
    palette = QPalette()
    for role, color in (
        (QPalette.Window, window), (QPalette.WindowText, text), (QPalette.Base, base),
        (QPalette.AlternateBase, window), (QPalette.Text, text), (QPalette.Button, button),
        (QPalette.ButtonText, text), (QPalette.ToolTipBase, base), (QPalette.ToolTipText, text),
        (QPalette.Highlight, highlight), (QPalette.HighlightedText, QColor("#ffffff")),
        (QPalette.Link, highlight), (QPalette.PlaceholderText, QColor("#8a8a93")),
    ):
        palette.setColor(role, color)
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        palette.setColor(QPalette.Disabled, role, QColor("#8a8a93"))
    app.setPalette(palette)
