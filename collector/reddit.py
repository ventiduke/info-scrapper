"""Reddit, through its official API (application-only sign-in)."""
from __future__ import annotations

import os
import re

from .common import Item, SourceError, iso, make_session

API = "https://oauth.reddit.com"
PERIODS = ((1, "day"), (7, "week"), (31, "month"), (366, "year"))


def period(days: int | None) -> str:
    return next((name for limit, name in PERIODS if days and days <= limit), "all")


def post_id(url: str) -> str | None:
    m = re.search(r"/comments/([a-z0-9]+)", url, re.I) or re.search(r"redd\.it/([a-z0-9]+)", url, re.I)
    return m.group(1).lower() if m else None


class Reddit:
    name = "reddit"

    def __init__(self):
        self.http = make_session()
        self.token = None

    @staticmethod
    def available() -> bool:
        return bool(os.getenv("REDDIT_CLIENT_ID") and os.getenv("REDDIT_CLIENT_SECRET"))

    def _get(self, path: str, **params):
        if not self.available():
            raise SourceError("Reddit needs API credentials (REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET).")
        if not self.token:
            r = self.http.post("https://www.reddit.com/api/v1/access_token", timeout=30,
                               auth=(os.environ["REDDIT_CLIENT_ID"], os.environ["REDDIT_CLIENT_SECRET"]),
                               data={"grant_type": "client_credentials"})
            token = r.json().get("access_token") if r.ok else None
            if not token:
                raise SourceError(f"Reddit rejected the API credentials (HTTP {r.status_code}).")
            self.token = token
        r = self.http.get(API + path, timeout=30, params={**params, "raw_json": 1},
                          headers={"Authorization": f"Bearer {self.token}"})
        if r.status_code in (403, 404):
            raise SourceError(f"Reddit could not open {path}: it is private, banned or does not exist.")
        if not r.ok:
            raise SourceError(f"Reddit returned HTTP {r.status_code} for {path}.")
        return r.json()

    @staticmethod
    def _item(d: dict, via: str) -> Item:
        text = d.get("selftext") or ""
        if not d.get("is_self") and d.get("url"):
            text = f"Links to: {d['url']}\n{text}".strip()
        return Item(id=f"reddit:{d['id']}", source="reddit", title=d.get("title", ""),
                    url=f"https://www.reddit.com{d.get('permalink', '')}", space=f"r/{d.get('subreddit', '')}",
                    created=iso(d.get("created_utc")), score=d.get("score"),
                    comment_count=d.get("num_comments"), text=text, via=via)

    def _listing(self, path: str, limit: int, via: str, **params) -> list[Item]:
        data = self._get(path, limit=min(limit, 100), **params)
        return [self._item(c["data"], via) for c in data["data"]["children"] if c.get("kind") == "t3"]

    def space(self, name: str, limit: int, days: int | None, query: str = "") -> list[Item]:
        name = re.sub(r"^/?r/", "", name.strip(), flags=re.I).strip("/")
        if query:
            return self._listing(f"/r/{name}/search", limit, "space", q=query, restrict_sr=1,
                                 sort="relevance", t=period(days))
        return self._listing(f"/r/{name}/top", limit, "space", t=period(days))

    def search(self, query: str, limit: int, days: int | None) -> list[Item]:
        return self._listing("/search", limit, "search", q=query, sort="relevance", t=period(days), type="link")

    def link(self, url: str) -> Item:
        pid = post_id(url)
        if not pid and "/s/" in url:  # share links redirect to the real post
            pid = post_id(self.http.head(url, allow_redirects=True, timeout=30).url)
        if not pid:
            raise SourceError(f"Not a Reddit post link: {url}")
        found = self._listing("/api/info", 1, "link", id=f"t3_{pid}")
        if not found:
            raise SourceError(f"Reddit has no post at {url}")
        return found[0]

    def hydrate(self, item: Item, comments: int) -> None:
        if not comments:
            return
        data = self._get(f"/comments/{item.id.split(':')[1]}", limit=comments * 2, depth=2, sort="top")
        found: list[tuple[int, str]] = []

        def walk(children):
            for c in children:
                d = c.get("data", {})
                body = d.get("body", "")
                if c.get("kind") != "t1":
                    continue
                if body not in ("", "[deleted]", "[removed]") and d.get("distinguished") != "moderator":
                    found.append((d.get("score") or 0, body))
                if d.get("replies"):
                    walk(d["replies"]["data"]["children"])

        walk(data[1]["data"]["children"])
        found.sort(key=lambda c: -c[0])
        item.comments = [body for _, body in found[:comments]]
