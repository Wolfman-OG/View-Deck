"""OAuth 2.0 for desktop apps: system browser, loopback redirect and PKCE."""
import base64
import hashlib
import secrets
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

import requests

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
REVOKE_URL = "https://oauth2.googleapis.com/revoke"
USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
YOUTUBE_SCOPE = "https://www.googleapis.com/auth/youtube.readonly"
SCOPES = ["openid", "email", "profile", YOUTUBE_SCOPE]


class AuthError(Exception):
    pass


class ExpiredGrant(AuthError):
    """The refresh token no longer works; the user must sign in again."""


def make_pkce():
    verifier = secrets.token_urlsafe(64)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return verifier, base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def build_auth_url(client_id, redirect_uri, state, challenge):
    return AUTH_URL + "?" + urlencode({
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",
        "prompt": "consent select_account",
    })


class _CallbackServer(HTTPServer):
    params = None
    state = ""


class _CallbackHandler(BaseHTTPRequestHandler):
    timeout = 5

    def do_GET(self):
        params = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
        # Ignore anything without our state value (favicon, other local processes).
        if params.get("state") != self.server.state:
            self.send_error(404)
            return
        self.server.params = params
        body = b"<h2>Done. You can close this tab and return to the app.</h2>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # never log the authorization code
        pass


def _post_token(data):
    response = requests.post(TOKEN_URL, data=data, timeout=30)
    payload = response.json()
    if response.status_code != 200:
        if payload.get("error") == "invalid_grant":
            raise ExpiredGrant("Your sign-in has expired. Add the account again.")
        raise AuthError(payload.get("error_description") or payload.get("error") or "Token error")
    return payload


def sign_in(client, cancelled, open_browser=webbrowser.open, timeout=300):
    """Run the browser flow. `cancelled` is a threading.Event. Returns tokens + profile."""
    verifier, challenge = make_pkce()
    with _CallbackServer(("127.0.0.1", 0), _CallbackHandler) as server:
        server.state = secrets.token_urlsafe(24)
        server.timeout = 0.5
        redirect_uri = f"http://127.0.0.1:{server.server_port}"
        url = build_auth_url(client["client_id"], redirect_uri, server.state, challenge)
        if not open_browser(url):
            raise AuthError("Could not open your web browser.")
        deadline = time.monotonic() + timeout
        while server.params is None:
            if cancelled.is_set():
                raise AuthError("Sign-in cancelled.")
            if time.monotonic() > deadline:
                raise AuthError("Sign-in timed out.")
            server.handle_request()
        params = server.params

    if "code" not in params:
        raise AuthError("Google sign-in failed: " + params.get("error", "no code returned"))
    tokens = _post_token({
        "client_id": client["client_id"],
        "client_secret": client["client_secret"],
        "code": params["code"],
        "code_verifier": verifier,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri,
    })
    if YOUTUBE_SCOPE not in tokens.get("scope", "").split():
        revoke(tokens.get("refresh_token") or tokens.get("access_token"))
        raise AuthError("YouTube access was not granted. Tick that box when signing in.")
    if not tokens.get("refresh_token"):
        raise AuthError("Google did not return a refresh token. Try again.")
    info = requests.get(USERINFO_URL, timeout=30,
                        headers={"Authorization": "Bearer " + tokens["access_token"]})
    info.raise_for_status()
    return tokens, info.json()


def refresh(client, refresh_token):
    return _post_token({
        "client_id": client["client_id"],
        "client_secret": client["client_secret"],
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    })


def revoke(token) -> bool:
    try:
        return requests.post(REVOKE_URL, data={"token": token}, timeout=15).status_code == 200
    except requests.RequestException:
        return False
