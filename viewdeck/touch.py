"""Touchscreen support: detection, larger menus and on-screen buttons."""
from PySide6.QtGui import QInputDevice

MODES = ("auto", "on", "off")

STYLE = """
QPushButton { min-height: 34px; padding: 2px 10px; }
QMenuBar::item { padding: 10px 16px; }
QMenu::item { padding: 12px 28px; }
"""


def has_touchscreen(devices=None) -> bool:
    devices = QInputDevice.devices() if devices is None else devices
    return any(d.type() == QInputDevice.DeviceType.TouchScreen for d in devices)


def enabled(mode, devices=None) -> bool:
    if mode in ("on", "off"):
        return mode == "on"
    return has_touchscreen(devices)
