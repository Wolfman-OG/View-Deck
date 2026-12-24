"""Accounts are separate browser profiles. Guest is always there."""
import re
import shutil
import uuid

from . import config

GUEST = {"id": "guest", "name": "Guest"}


class Profiles:
    def __init__(self):
        self.path = config.data_dir() / "profiles.json"
        data = config.read_json(self.path, {})
        self.accounts = data.get("accounts", [])
        self.active_id = data.get("active", GUEST["id"])
        if not any(p["id"] == self.active_id for p in self.all()):
            self.active_id = GUEST["id"]

    def all(self):
        return [GUEST] + self.accounts

    def get(self, profile_id):
        return next(p for p in self.all() if p["id"] == profile_id)

    def folder(self, profile_id):
        if not re.fullmatch(r"guest|[0-9a-f]{32}", profile_id):
            raise ValueError("Invalid profile id")
        return config.data_dir() / "browser" / profile_id

    def _save(self):
        config.write_json(self.path, {"accounts": self.accounts, "active": self.active_id})

    def add(self, name):
        name = name.strip()
        if not name:
            raise ValueError("Enter a name for the account.")
        profile = {"id": uuid.uuid4().hex, "name": name}
        self.accounts.append(profile)
        self.active_id = profile["id"]
        self._save()
        return profile

    def switch(self, profile_id):
        self.get(profile_id)
        self.active_id = profile_id
        self._save()

    def remove(self, profile_id):
        """Delete the account and its cookies. Raises OSError if files are in use."""
        if profile_id == GUEST["id"]:
            return
        folder = self.folder(profile_id)
        if folder.exists():
            shutil.rmtree(folder)
        self.accounts = [p for p in self.accounts if p["id"] != profile_id]
        if self.active_id == profile_id:
            self.active_id = GUEST["id"]
        self._save()
