"""Multiple accounts. Profile data is a JSON file; refresh tokens go in the OS keyring."""
import threading
import time

import keyring

from . import APP_NAME, auth
from .config import data_dir, read_json, write_json


class AccountStore:
    def __init__(self, path=None, secrets=keyring):
        self.path = path or data_dir() / "accounts.json"
        self.secrets = secrets
        data = read_json(self.path, {})
        self.accounts = data.get("accounts", [])
        self.active_id = data.get("active")
        self._access = {}
        self._lock = threading.RLock()

    def _save(self):
        write_json(self.path, {"accounts": self.accounts, "active": self.active_id})

    @property
    def active(self):
        return next((a for a in self.accounts if a["id"] == self.active_id), None)

    def switch(self, account_id):
        if any(a["id"] == account_id for a in self.accounts):
            self.active_id = account_id
            self._save()

    def add(self, tokens, profile):
        account = {"id": profile["sub"], "email": profile.get("email", ""),
                   "name": profile.get("name") or profile.get("email", "Account")}
        with self._lock:
            self.secrets.set_password(APP_NAME, account["id"], tokens["refresh_token"])
            self.accounts = [a for a in self.accounts if a["id"] != account["id"]] + [account]
            self.active_id = account["id"]
            self._access[account["id"]] = (
                tokens["access_token"], time.time() + tokens.get("expires_in", 3600))
            self._save()
        return account

    def access_token(self, client, account_id, force=False):
        with self._lock:
            token, expires = self._access.get(account_id, (None, 0))
            if token and not force and time.time() < expires - 60:
                return token
            refresh_token = self.secrets.get_password(APP_NAME, account_id)
            if not refresh_token:
                raise auth.ExpiredGrant("No saved sign-in. Add the account again.")
            tokens = auth.refresh(client, refresh_token)
            self._access[account_id] = (
                tokens["access_token"], time.time() + tokens.get("expires_in", 3600))
            return tokens["access_token"]

    def remove(self, account_id) -> bool:
        """Delete local data and revoke access. Returns False if revocation failed."""
        with self._lock:
            token = self.secrets.get_password(APP_NAME, account_id)
            revoked = auth.revoke(token) if token else True
            if token:
                self.secrets.delete_password(APP_NAME, account_id)
            self._access.pop(account_id, None)
            self.accounts = [a for a in self.accounts if a["id"] != account_id]
            if self.active_id == account_id:
                self.active_id = self.accounts[0]["id"] if self.accounts else None
            self._save()
        return revoked
