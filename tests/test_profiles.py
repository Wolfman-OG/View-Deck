import pytest

from viewdeck import browser
from viewdeck.profiles import Profiles


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("VIEWDECK_HOME", str(tmp_path))


def test_accounts_add_switch_persist_and_remove():
    profiles = Profiles()
    assert profiles.active_id == "guest"
    a, b = profiles.add("Home"), profiles.add("Work")
    profiles.switch(a["id"])
    assert Profiles().active_id == a["id"]
    assert profiles.folder(a["id"]) != profiles.folder(b["id"])
    profiles.folder(a["id"]).mkdir(parents=True)
    profiles.remove(a["id"])
    assert not profiles.folder(a["id"]).exists() and profiles.active_id == "guest"
    with pytest.raises(ValueError):
        profiles.folder("../x")


def test_browser_command(tmp_path):
    args = browser.command("chromium", tmp_path, dark=True)
    assert f"--user-data-dir={tmp_path}" in args and "--force-dark-mode" in args
    assert "--enable-spatial-navigation" in args
    assert not any("automation" in a or "remote-debugging" in a for a in args)


def test_packaged_app_restores_library_path(monkeypatch):
    monkeypatch.setattr(browser.sys, "frozen", True, raising=False)
    monkeypatch.setattr(browser.sys, "platform", "linux")
    monkeypatch.setenv("LD_LIBRARY_PATH", "/opt/viewdeck/_internal")
    monkeypatch.delenv("LD_LIBRARY_PATH_ORIG", raising=False)
    assert "LD_LIBRARY_PATH" not in browser.clean_environment()
