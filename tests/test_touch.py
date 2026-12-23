import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QInputDevice
from PySide6.QtWidgets import QApplication, QListWidget, QScroller

from viewdeck import touch


class Device:
    def __init__(self, kind):
        self.kind = kind

    def type(self):
        return self.kind


def test_automatic_follows_hardware_and_override_wins():
    screen = [Device(QInputDevice.DeviceType.TouchScreen)]
    mouse = [Device(QInputDevice.DeviceType.Mouse)]
    assert touch.enabled("auto", screen) and not touch.enabled("auto", mouse)
    assert touch.enabled("on", mouse) and not touch.enabled("off", screen)


def test_scrolling_and_row_height_can_be_toggled():
    app = QApplication.instance() or QApplication([])
    view = QListWidget()
    view.addItem("a")
    touch.set_scrolling(view, True)
    touch.set_row_height(view, 52)
    assert QScroller.hasScroller(view.viewport()) and view.item(0).sizeHint().height() == 52
    touch.set_scrolling(view, False)
    touch.set_row_height(view, None)
    assert not view.item(0).sizeHint().isValid()
    assert app
