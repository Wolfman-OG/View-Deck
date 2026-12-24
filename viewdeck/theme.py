"""Dark (default), light and follow-the-system themes with a TV-style look."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

THEMES = ("dark", "light", "system")
ACCENT = "#ff0033"

_COLORS = {
    #          window     base       text       button     selected   selected text
    "light": ("#ffffff", "#ffffff", "#0f0f0f", "#ececec", "#0f0f0f", "#ffffff"),
    "dark":  ("#0f0f0f", "#0f0f0f", "#f1f1f1", "#272727", "#f1f1f1", "#0f0f0f"),
}

STYLE = """
QMenuBar { font-size: 14px; }
QMenu::item:selected { background: palette(highlight); color: palette(highlighted-text); }
QPushButton { background: palette(button); border: 2px solid transparent;
              border-radius: 14px; padding: 3px 16px; min-height: 22px; }
QPushButton:hover { border-color: palette(text); }
QPushButton:focus { border-color: %s; }
""" % ACCENT


def resolve(choice, app):
    if choice in _COLORS:
        return choice
    return "dark" if app.styleHints().colorScheme() == Qt.ColorScheme.Dark else "light"


def apply(app, choice):
    hints = app.styleHints()
    # Also themes native parts such as dialogs.
    if choice in _COLORS:
        hints.setColorScheme(Qt.ColorScheme.Dark if choice == "dark" else Qt.ColorScheme.Light)
        name = choice
    else:
        hints.unsetColorScheme()
        name = "dark" if hints.colorScheme() == Qt.ColorScheme.Dark else "light"
    window, base, text, button, selected, selected_text = map(QColor, _COLORS[name])
    palette = QPalette()
    for role, color in (
        (QPalette.Window, window), (QPalette.WindowText, text), (QPalette.Base, base),
        (QPalette.AlternateBase, window), (QPalette.Text, text), (QPalette.Button, button),
        (QPalette.ButtonText, text), (QPalette.ToolTipBase, button), (QPalette.ToolTipText, text),
        (QPalette.Highlight, selected), (QPalette.HighlightedText, selected_text),
        (QPalette.Link, QColor("#3ea6ff" if name == "dark" else "#065fd4")),
        (QPalette.PlaceholderText, QColor("#8a8a8a")),
    ):
        palette.setColor(role, color)
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        palette.setColor(QPalette.Disabled, role, QColor("#8a8a8a"))
    app.setPalette(palette)
