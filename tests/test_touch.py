from PySide6.QtGui import QInputDevice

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
