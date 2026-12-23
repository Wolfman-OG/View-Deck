"""The few YouTube Data API v3 calls the app needs."""
import html

import requests

BASE = "https://www.googleapis.com/youtube/v3/"


class ApiError(Exception):
    def __init__(self, message, reason=""):
        super().__init__(message)
        self.reason = reason

    @property
    def quota(self):
        return self.reason in ("quotaExceeded", "rateLimitExceeded", "dailyLimitExceeded")


def thumbnail(snippet):
    thumbs = snippet.get("thumbnails") or {}
    for size in ("medium", "default", "high"):
        if size in thumbs:
            return thumbs[size]["url"]
    return ""


def to_item(raw):
    """Turn any API resource into {kind, id, title, subtitle, thumb} (or None)."""
    snippet = raw.get("snippet", {})
    kind = raw.get("kind", "")
    ident = raw.get("id")
    if kind == "youtube#subscription":
        kind, ident = "channel", snippet.get("resourceId", {}).get("channelId")
        owner = "Channel"
    elif kind == "youtube#playlist":
        kind, owner = "playlist", "Playlist"
    elif kind == "youtube#playlistItem":
        kind, ident = "video", snippet.get("resourceId", {}).get("videoId")
        owner = snippet.get("videoOwnerChannelTitle")
        if not owner:  # deleted or private video
            return None
    else:
        owner = snippet.get("channelTitle", "")
        if isinstance(ident, dict):
            ident = ident.get("videoId")
        kind = "video"
    if not ident:
        return None
    # search.list returns HTML-escaped titles
    return {"kind": kind, "id": ident, "title": html.unescape(snippet.get("title", "")),
            "subtitle": owner, "thumb": thumbnail(snippet)}


class YouTube:
    def __init__(self, token_provider, session=requests):
        self.token = token_provider  # token_provider(force: bool) -> str
        self.session = session

    def get(self, resource, **params):
        for attempt in range(2):
            response = self.session.get(
                BASE + resource, timeout=30,
                params={k: v for k, v in params.items() if v is not None},
                headers={"Authorization": "Bearer " + self.token(attempt > 0)})
            if response.status_code != 401:
                break
        if response.status_code != 200:
            try:
                error = response.json()["error"]
                reason = (error.get("errors") or [{}])[0].get("reason", "")
                message = error.get("message", "Request failed")
            except (ValueError, KeyError):
                reason, message = "", f"HTTP {response.status_code}"
            raise ApiError(message, reason)
        return response.json()

    def _page(self, resource, **params):
        data = self.get(resource, maxResults=25, **params)
        items = [i for i in map(to_item, data.get("items", [])) if i]
        return items, data.get("nextPageToken")

    def subscriptions(self, page=None):
        return self._page("subscriptions", part="snippet", mine="true",
                          order="alphabetical", pageToken=page)

    def playlists(self, page=None):
        return self._page("playlists", part="snippet", mine="true", pageToken=page)

    def playlist_videos(self, playlist_id, page=None):
        return self._page("playlistItems", part="snippet", playlistId=playlist_id, pageToken=page)

    def channel_videos(self, channel_id, page=None):
        data = self.get("channels", part="contentDetails", id=channel_id)
        if not data.get("items"):
            return [], None
        uploads = data["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        return self.playlist_videos(uploads, page)

    def liked(self, page=None):
        return self._page("videos", part="snippet", myRating="like", pageToken=page)

    def popular(self, page=None):
        return self._page("videos", part="snippet", chart="mostPopular", pageToken=page)

    def search(self, query, page=None):
        return self._page("search", part="snippet", q=query, type="video",
                          videoEmbeddable="true", pageToken=page)
