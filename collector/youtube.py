"""YouTube: the Data API when YOUTUBE_API_KEY is set, yt-dlp when it is not."""
from __future__ import annotations

import os
import re
import threading
import time
from datetime import datetime, timedelta, timezone

from .common import CORPUS, Item, SourceError, iso, make_session, write_text

API = "https://www.googleapis.com/youtube/v3/"


def video_id(url: str) -> str | None:
    m = re.search(r"(?:[?&]v=|youtu\.be/|/shorts/|/live/|/embed/)([\w-]{11})(?![\w-])", url)
    return m.group(1) if m else None


def channel_url(value: str) -> str:
    value = value.strip().rstrip("/")
    if value.startswith("@"):
        return f"https://www.youtube.com/{value}"
    return re.sub(r"/(videos|featured|streams|shorts|playlists|about)$", "", value)


class _Quiet:
    def debug(self, _): pass
    info = warning = error = debug


def _number(value) -> int | None:
    return int(value) if value not in (None, "") else None


MAX_REFUSALS = 5
REFUSED = "YouTube blocked this computer's keyless request. A free YOUTUBE_API_KEY avoids this."


class Refused(SourceError):
    """YouTube turned away a request made without a key."""


def _seconds(duration: str) -> int | None:
    """YouTube writes lengths as PT1H2M3S."""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration)
    if not m or not any(m.groups()):
        return None
    d, h, mins, s = (int(g or 0) for g in m.groups())
    return ((d * 24 + h) * 60 + mins) * 60 + s


class YouTube:
    name = "youtube"

    def __init__(self):
        self.key = os.getenv("YOUTUBE_API_KEY", "")
        self.http = make_session()
        self.transcript_failures = 0
        self.transcript_lock = threading.Lock()
        self.blocked = False
        self.refusals = 0  # keyless refusals in a row

    # --- transport ---

    def _api(self, endpoint: str, **params) -> dict:
        r = self.http.get(API + endpoint, params=params, headers={"X-Goog-Api-Key": self.key}, timeout=30)
        if not r.ok:
            try:
                reason = r.json()["error"]["message"]
            except Exception:
                reason = f"HTTP {r.status_code}"
            raise SourceError(f"YouTube API: {re.sub(r'<[^>]+>', '', reason)}")
        return r.json()

    @staticmethod
    def _ytdlp(target: str, **options) -> dict:
        import yt_dlp
        base = {"quiet": True, "skip_download": True, "ignore_no_formats_error": True, "logger": _Quiet(),
                "js_runtimes": {"deno": {}, "node": {}}, "socket_timeout": 30}
        try:
            with yt_dlp.YoutubeDL({**base, **options}) as ydl:
                return ydl.extract_info(target, download=False) or {}
        except yt_dlp.utils.DownloadError as e:
            message = re.sub(r"\x1b\[[0-9;]*m|^ERROR: ", "", str(e))
            if "not a bot" in message or "player response" in message:
                raise Refused(REFUSED) from e
            raise SourceError(f"YouTube: {message[:200]}") from e

    # --- API responses to items ---

    def _details(self, ids: list[str], via: str) -> list[Item]:
        items = []
        for start in range(0, len(ids), 50):
            data = self._api("videos", part="snippet,statistics,contentDetails", id=",".join(ids[start:start + 50]))
            for v in data.get("items", []):
                s, n = v["snippet"], v.get("statistics", {})
                items.append(Item(
                    id=f"youtube:{v['id']}", source="youtube", title=s["title"],
                    url=f"https://www.youtube.com/watch?v={v['id']}", space=s.get("channelTitle", ""),
                    created=s.get("publishedAt", "").replace("Z", "+00:00"), score=_number(n.get("likeCount")),
                    views=_number(n.get("viewCount")), comment_count=_number(n.get("commentCount")),
                    text=s.get("description", ""), via=via,
                    seconds=_seconds(v.get("contentDetails", {}).get("duration", ""))))
        return items

    @staticmethod
    def _entry(e: dict, via: str, channel: str = "") -> Item:
        return Item(id=f"youtube:{e['id']}", source="youtube", title=e.get("title") or "",
                    url=f"https://www.youtube.com/watch?v={e['id']}", space=e.get("channel") or channel,
                    created=iso(e.get("timestamp")), views=_number(e.get("view_count")),
                    text=e.get("description") or "", via=via, seconds=_number(e.get("duration")))

    # --- the source interface ---

    def space(self, name: str, limit: int, days: int | None, query: str = "") -> list[Item]:
        url = channel_url(name)
        if not self.key:
            target = f"{url}/search?query={requests_quote(query)}" if query else f"{url}/videos"
            data = self._ytdlp(target, extract_flat=True, playlistend=limit)
            return [self._entry(e, "space", data.get("channel") or "") for e in data.get("entries", [])
                    if e and len(e.get("id", "")) == 11]
        tail = url.rsplit("/", 1)[-1]
        who = {"id": tail} if tail.startswith("UC") else {"forHandle": tail}
        found = self._api("channels", part="id,contentDetails", **who).get("items")
        if not found:
            raise SourceError(f"YouTube has no channel called {name}")
        if query:
            data = self._api("search", part="id", type="video", q=query, channelId=found[0]["id"],
                             maxResults=min(limit, 50))
            return self._details([i["id"]["videoId"] for i in data["items"]], "space")
        uploads = found[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        data = self._api("playlistItems", part="contentDetails", playlistId=uploads, maxResults=min(limit, 50))
        return self._details([i["contentDetails"]["videoId"] for i in data["items"]], "space")

    def search(self, query: str, limit: int, days: int | None) -> list[Item]:
        if not self.key:
            data = self._ytdlp(f"ytsearch{limit}:{query}", extract_flat=True)
            return [self._entry(e, "search") for e in data.get("entries", []) if e and len(e.get("id", "")) == 11]
        extra = {}
        if days:
            after = datetime.now(timezone.utc) - timedelta(days=days)
            extra["publishedAfter"] = after.strftime("%Y-%m-%dT%H:%M:%SZ")
        data = self._api("search", part="id", type="video", q=query, maxResults=min(limit, 50), **extra)
        return self._details([i["id"]["videoId"] for i in data["items"]], "search")

    def link(self, url: str) -> Item:
        vid = video_id(url)
        if not vid:
            raise SourceError(f"Not a YouTube video link: {url}")
        if self.key:
            found = self._details([vid], "link")
            if not found:
                raise SourceError(f"YouTube has no public video at {url}")
            return found[0]
        return self._entry(self._ytdlp(f"https://www.youtube.com/watch?v={vid}"), "link")

    def hydrate(self, item: Item, comments: int) -> None:
        vid = item.id.split(":")[1]
        if self.key:
            if comments and item.comment_count:
                try:
                    data = self._api("commentThreads", part="snippet", videoId=vid, order="relevance",
                                     textFormat="plainText", maxResults=min(comments, 100))
                    item.comments = [t["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                                     for t in data.get("items", [])]
                except SourceError:
                    pass  # comments are turned off on this video
        else:
            if self.refusals >= MAX_REFUSALS:
                raise Refused(REFUSED)  # asking again only takes time and prolongs the block
            limits = [str(comments), str(comments), "0", "0"]
            try:
                v = self._ytdlp(item.url, getcomments=comments > 0,
                                extractor_args={"youtube": {"max_comments": limits, "comment_sort": ["top"]}})
            except Refused:
                self.refusals += 1
                raise
            self.refusals = 0
            item.created = iso(v.get("timestamp")) or item.created
            item.score, item.views = v.get("like_count"), v.get("view_count")
            item.seconds = _number(v.get("duration")) or item.seconds
            item.text = v.get("description") or item.text
            item.comments = [c["text"] for c in v.get("comments") or [] if c.get("text")]
        transcript = self._transcript(vid)
        if transcript:
            item.text = f"{item.text}\n\nTranscript:\n{transcript}".strip()

    def _transcript(self, vid: str) -> str:
        """The spoken text. YouTube refuses whoever asks too often, so each transcript is fetched once
        and kept, requests are spaced out, and a refusal ends the attempts for this run."""
        from youtube_transcript_api import YouTubeTranscriptApi
        from youtube_transcript_api._errors import NoTranscriptFound, RequestBlocked, TranscriptsDisabled
        kept = CORPUS / "transcripts" / f"{vid}.txt"
        if kept.exists():
            return kept.read_text(encoding="utf-8").strip()
        with self.transcript_lock:
            if self.blocked:
                self.transcript_failures += 1
                return ""
            try:
                found = YouTubeTranscriptApi().fetch(vid, languages=("en", "en-US", "en-GB"))
            except (NoTranscriptFound, TranscriptsDisabled):
                return ""
            except Exception as e:  # carry on without it
                self.blocked = isinstance(e, RequestBlocked)
                self.transcript_failures += 1
                return ""
            finally:
                time.sleep(1)
        text = " ".join(s.text for s in found)
        write_text(kept, text)
        return text


def requests_quote(text: str) -> str:
    from urllib.parse import quote_plus
    return quote_plus(text)
