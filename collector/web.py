"""Any other web page: the main article text."""
from __future__ import annotations

from urllib.parse import urlparse

from .common import Item, SourceError, make_session
from .repos import find_links

MAX_BYTES = 5_000_000


class Web:
    name = "web"

    def __init__(self):
        self.http = make_session()

    def link(self, url: str) -> Item:
        import trafilatura
        if urlparse(url).scheme not in ("http", "https"):
            raise SourceError(f"Not a web address: {url}")
        r = self.http.get(url, timeout=30)
        if not r.ok:
            raise SourceError(f"{url} returned HTTP {r.status_code}.")
        if "html" not in r.headers.get("Content-Type", "html"):
            raise SourceError(f"{url} is not a web page ({r.headers.get('Content-Type')}).")
        page = trafilatura.bare_extraction(r.content[:MAX_BYTES], url=url, with_metadata=True)
        if not page or not page.text:
            raise SourceError(f"No readable article text found at {url}")
        return Item(id=f"web:{url}", source="web", title=page.title or url, url=url,
                    space=urlparse(url).netloc.removeprefix("www."),
                    created=f"{page.date}T00:00:00+00:00" if page.date else "", text=page.text,
                    links=find_links(r.text[:MAX_BYTES])[:40])

    def hydrate(self, item: Item, comments: int) -> None:
        pass
