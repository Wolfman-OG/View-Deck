"""Touchscreen support: detection, finger scrolling and larger controls."""
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QInputDevice
from PySide6.QtWidgets import QAbstractItemView, QScroller

MODES = ("auto", "on", "off")

STYLE = """
QPushButton, QLineEdit, QComboBox { min-height: 34px; padding: 2px 10px; }
QComboBox QAbstractItemView { min-height: 48px; }
QMenuBar::item { padding: 10px 16px; }
QMenu::item { padding: 12px 28px; }
QMenu::item:selected { background: palette(highlight); color: palette(highlighted-text); }
QScrollBar:vertical { width: 20px; }
"""


def has_touchscreen(devices=None) -> bool:
    devices = QInputDevice.devices() if devices is None else devices
    return any(d.type() == QInputDevice.DeviceType.TouchScreen for d in devices)


def enabled(mode, devices=None) -> bool:
    if mode in ("on", "off"):
        return mode == "on"
    return has_touchscreen(devices)


def set_scrolling(view, on):
    """Finger swipes scroll the list; mouse behaviour is unchanged."""
    view.setVerticalScrollMode(
        QAbstractItemView.ScrollPerPixel if on else QAbstractItemView.ScrollPerItem)
    if on:
        QScroller.grabGesture(view.viewport(), QScroller.TouchGesture)
    else:
        QScroller.ungrabGesture(view.viewport())


def set_row_height(view, height):
    """height=None restores the default row size."""
    for index in range(view.count()):
        view.item(index).setSizeHint(QSize(0, height) if height else QSize())
