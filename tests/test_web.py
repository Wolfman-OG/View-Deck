from PySide6.QtCore import QUrl

from viewdeck.web import classify


def test_links_are_kept_blocked_or_sent_out():
    assert classify(QUrl("https://www.youtube.com/watch?v=x")) == "stay"
    assert classify(QUrl("https://consent.youtube.com/m")) == "stay"
    assert classify(QUrl("https://accounts.google.com/ServiceLogin")) == "signin"
    assert classify(QUrl("https://www.youtube.com/signin?x=1")) == "signin"
    assert classify(QUrl("https://notyoutube.com/")) == "external"
