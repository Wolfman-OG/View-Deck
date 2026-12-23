import threading
from urllib.parse import parse_qs, urlparse

import pytest
import requests

from viewdeck import accounts, api, auth, config


class Response:
    def __init__(self, status, data):
        self.status_code, self.data = status, data

    def json(self):
        return self.data

    def raise_for_status(self):
        pass


class Keyring(dict):
    def set_password(self, service, user, value):
        self[user] = value

    def get_password(self, service, user):
        return self.get(user)

    def delete_password(self, service, user):
        del self[user]


def test_parse_client_accepts_desktop_and_rejects_web():
    assert config.parse_client({"installed": {"client_id": "a"}})["client_id"] == "a"
    with pytest.raises(ValueError):
        config.parse_client({"web": {"client_id": "a"}})


def test_multiple_accounts_switch_persist_and_remove(tmp_path, monkeypatch):
    monkeypatch.setattr(auth, "revoke", lambda token: True)
    secrets = Keyring()
    path = tmp_path / "accounts.json"
    store = accounts.AccountStore(path, secrets)
    for sub in ("1", "2"):
        store.add({"refresh_token": "r" + sub, "access_token": "a" + sub},
                  {"sub": sub, "email": f"u{sub}@example.com"})
    assert store.active_id == "2"
    store.switch("1")
    assert accounts.AccountStore(path, secrets).active_id == "1"
    assert store.access_token({}, "2") == "a2"
    assert "r1" not in path.read_text()  # tokens never go in the JSON file
    assert store.remove("1")
    assert store.active_id == "2" and "1" not in secrets


def test_sign_in_loopback_flow(monkeypatch):
    posted = {}

    def fake_post(url, data, timeout):
        posted.update(data)
        return Response(200, {"access_token": "a", "refresh_token": "r",
                              "scope": " ".join(auth.SCOPES)})

    real_get = requests.get
    monkeypatch.setattr(requests, "post", fake_post)
    monkeypatch.setattr(requests, "get",
                        lambda *a, **k: Response(200, {"sub": "1", "email": "x@y.z"}))

    def browser(url):
        query = parse_qs(urlparse(url).query)
        target = query["redirect_uri"][0]
        state = query["state"][0]

        def visit():
            assert real_get(target + "/?state=wrong&code=bad", timeout=5).status_code == 404
            real_get(f"{target}/?state={state}&code=good", timeout=5)

        threading.Thread(target=visit).start()
        return True

    tokens, profile = auth.sign_in({"client_id": "c", "client_secret": ""},
                                   threading.Event(), browser, timeout=10)
    assert posted["code"] == "good" and posted["code_verifier"]
    assert tokens["refresh_token"] == "r" and profile["sub"] == "1"


def test_items_are_normalised():
    search = api.to_item({"kind": "youtube#searchResult", "id": {"videoId": "v"},
                          "snippet": {"title": "A &amp; B"}})
    assert (search["kind"], search["id"], search["title"]) == ("video", "v", "A & B")
    sub = api.to_item({"kind": "youtube#subscription",
                       "snippet": {"title": "C", "resourceId": {"channelId": "UC1"}}})
    assert (sub["kind"], sub["id"]) == ("channel", "UC1")
    deleted = {"kind": "youtube#playlistItem", "snippet": {"resourceId": {"videoId": "v"}}}
    assert api.to_item(deleted) is None


def test_api_retries_once_after_401_and_reports_quota():
    replies = [Response(401, {}), Response(403, {"error": {
        "message": "quota", "errors": [{"reason": "quotaExceeded"}]}})]
    forced = []

    class Session:
        def get(self, *args, **kwargs):
            return replies.pop(0)

    client = api.YouTube(lambda force: forced.append(force) or "t", Session())
    with pytest.raises(api.ApiError) as error:
        client.search("x")
    assert error.value.quota and forced == [False, True]
