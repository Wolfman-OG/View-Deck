import re

from viewdeck.helpview import ROOT


def test_every_help_screenshot_exists():
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", (ROOT / "HELP.md").read_text(encoding="utf-8"))
    assert images and all((ROOT / image).is_file() for image in images)
