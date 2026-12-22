"""Shared pieces: the item shape, HTTP, text handling, and project files."""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"
CORPUS = ROOT / "corpus"
EARLIER = ROOT / "earlier"  # full text of earlier runs, downloaded by the workflow
USER_AGENT = "info-scrapper/0.1 (personal research tool)"
EXCERPT_CHARS = 280


class SourceError(Exception):
    """A source could not be read. The message is shown to the user as is."""


@dataclass
class Item:
    id: str                 # unique across sources, e.g. "reddit:abc123"
    source: str             # reddit | youtube | hackernews | github | web
    title: str
    url: str
    space: str = ""         # r/name, channel name, or site
    created: str = ""       # ISO date-time, UTC
    score: int | None = None        # upvotes, points, likes or stars
    views: int | None = None
    comment_count: int | None = None
    text: str = ""
    comments: list[str] = field(default_factory=list)
    via: str = "link"       # link | space | search | similar | found
    similar_to: str = ""
    seconds: int | None = None  # length of a video
    notes: str = ""             # written by someone who watched the video
    links: list[str] = field(default_factory=list)         # repos linked in comments, even ones not kept
    mentioned_by: list[str] = field(default_factory=list)  # ids of the items that link to a repo
    fit: int | None = None      # how well a repo suits the subject, 0 to 100
    warnings: list[str] = field(default_factory=list)      # what the safety check noticed
    held: bool = False          # the safety check kept its text out

    def full_text(self) -> str:
        return "\n".join([self.title, self.notes, self.text, *self.comments])

    def public(self) -> dict:
        """The version that is committed: no comments, only an excerpt."""
        data = asdict(self)
        del data["notes"], data["links"], data["fit"]
        for optional in ("mentioned_by", "warnings", "held"):
            if not data[optional]:
                del data[optional]
        text = re.sub(r"\s+", " ", data.pop("text")).strip()
        data["comments_read"] = len(data.pop("comments"))
        data["excerpt"] = text[:EXCERPT_CHARS].rstrip() + ("…" if len(text) > EXCERPT_CHARS else "")
        return data


def make_session() -> requests.Session:
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    retry = Retry(total=3, backoff_factor=1.5, status_forcelist=(429, 500, 502, 503, 504),
                  allowed_methods=("GET", "POST"), raise_on_status=False)
    session.mount("https://", HTTPAdapter(max_retries=retry, pool_maxsize=8))
    return session


def iso(timestamp: float | int | None) -> str:
    if not timestamp:
        return ""
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat(timespec="seconds")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def age_days(item: Item) -> float | None:
    if not item.created:
        return None
    created = datetime.fromisoformat(item.created.replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - created).total_seconds() / 86400


# --- text -----------------------------------------------------------------

STOPWORDS = frozenset("""
a able about above actually after again against ago ain all almost already also although always am an and
another any anybody anyone anything are aren around as ask at away back bad be because been before being
below best better between big both but by came can cannot cant come comes coming could couldn day days did
didn didnt do does doesn doesnt doing don done dont down during each either else end enough especially etc
even ever every everyone everything far feel few find first for found from full further gave get gets
getting give given go goes going gone gonna good got gotta great guy guys had hard has hasn have haven
having he help her here hers herself hey hi him himself his how however https http i id if im in instead
into is isn isnt it its itself ive just keep kind know last least less let lets like literally little ll
long look looking looks lot lots love made make makes making many may maybe me mean might mine more most
mostly much must my myself need needs never new next nice no nobody none nor not nothing now of off often
oh ok okay old on once one ones only onto or other others otherwise our ours out over own part people per
perhaps please point post pretty probably put quite rather re read real really reddit right said same saw
say saying says see seem seems seen set she should shouldn show since so some someone something sometimes
soon still stuff such sure take takes taking tell than thank thanks that thats the their them themselves
then there theres these they theyre thing things think this those though thought three through thus time
times to today together told too took toward tried try trying two under until up upon us use used useful
user users uses using usually ve version very via video want wanted wants was wasn way ways we week well
went were what whats when where whether which while who whole whom whose why will with within without won
work worked working works worth would wouldn wrong www year years yes yet you your youre yours yourself
com org net html amp gt lt nbsp comment comments removed deleted channel subscribe watch
transcript link links linkedin twitter instagram facebook tiktok newsletter sponsor timestamps intro outro
""".split())

WORD = re.compile(r"[a-z0-9][a-z0-9+#.\-]*[a-z0-9+#]|[a-z]", re.I)
# Two-letter words that carry a subject. Other very short words are dropped.
SHORT_WORDS = frozenset("ai ar vr xr ui ux ml 2d 3d 4k pc js ts c# c+ qa hr tv".split())
URL = re.compile(r"https?://\S+")


def tokens(text: str) -> list[str]:
    """Lower-case words with links and stopwords removed."""
    words = (w.lower() for w in WORD.findall(URL.sub(" ", text).replace("’", "'")))
    return [w for w in words if (len(w) > 2 or w in SHORT_WORDS) and w not in STOPWORDS and not w.isdigit()]


def tfidf(texts: list[str]) -> list[dict[str, float]]:
    """Unit-length TF-IDF vectors."""
    counts = [Counter(tokens(t)) for t in texts]
    df = Counter(term for c in counts for term in c)
    vectors = []
    for c in counts:
        v = {t: (1 + math.log(n)) * (math.log((1 + len(texts)) / (1 + df[t])) + 1) for t, n in c.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vectors.append({t: x / norm for t, x in v.items()})
    return vectors


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(b) < len(a):
        a, b = b, a
    return sum(x * b.get(t, 0.0) for t, x in a.items())


# --- project files --------------------------------------------------------

PROJECT_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,59}$")


def project_dir(project_id: str) -> Path:
    if not PROJECT_ID.match(project_id):
        raise SystemExit(f"Not a valid project id: {project_id!r}")
    return PROJECTS / project_id


def read_json(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")
