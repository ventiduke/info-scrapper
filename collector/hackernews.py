"""Hacker News, through the free Algolia search API."""
from __future__ import annotations

import html
import re
import time

from .common import Item, SourceError, make_session

API = "https://hn.algolia.com/api/v1/"


def plain(markup: str | None) -> str:
    text = re.sub(r"<p>|<br\s*/?>", "\n", markup or "")
    return html.unescape(re.sub(r"<[^>]+>", "", text)).strip()


class HackerNews:
    name = "hackernews"

    def __init__(self):
        self.http = make_session()

    def _get(self, path: str, **params) -> dict:
        r = self.http.get(API + path, params=params, timeout=30)
        if not r.ok:
            raise SourceError(f"Hacker News returned HTTP {r.status_code}.")
        return r.json()

    @staticmethod
    def _item(d: dict, via: str) -> Item:
        ref = d.get("objectID") or d.get("id")
        text = plain(d.get("story_text") or d.get("text"))
        if d.get("url"):
            text = f"Links to: {d['url']}\n{text}".strip()
        return Item(id=f"hackernews:{ref}", source="hackernews", title=d.get("title") or "",
                    url=f"https://news.ycombinator.com/item?id={ref}", space="Hacker News",
                    created=(d.get("created_at") or "").replace(".000Z", "+00:00").replace("Z", "+00:00"),
                    score=d.get("points"), comment_count=d.get("num_comments"), text=text, via=via)

    def search(self, query: str, limit: int, days: int | None) -> list[Item]:
        params = {"query": query, "tags": "story", "hitsPerPage": min(limit, 100)}
        if days:
            params["numericFilters"] = f"created_at_i>{int(time.time()) - days * 86400}"
        return [self._item(h, "search") for h in self._get("search", **params)["hits"]]

    def link(self, url: str) -> Item:
        m = re.search(r"id=(\d+)", url)
        if not m:
            raise SourceError(f"Not a Hacker News link: {url}")
        return self._item(self._get(f"items/{m.group(1)}"), "link")

    def hydrate(self, item: Item, comments: int) -> None:
        if comments and item.comment_count != 0:
            data = self._get(f"items/{item.id.split(':')[1]}")
            item.comments = [t for t in (plain(c.get("text")) for c in data.get("children", [])) if t][:comments]
