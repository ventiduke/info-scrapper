"""Public GitHub repositories: links you give, and ones that posts, comments and video notes mention.

Only documentation is read, as text, through GitHub's own addresses. Nothing is cloned, installed or run.
Source code is left out on purpose: the documents say what a project is for and how it is used, while code
is bulky and is the part most able to do harm.
"""
from __future__ import annotations

import json
import math
import os
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, unquote

from .common import Item, SourceError, age_days, cosine, make_session, tfidf
from .safety import check

API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"
LINK = re.compile(r"(?<![\w.-])(?:https?://)?(?:www\.)?github\.com/([a-z\d][a-z\d-]{0,38})/([\w.-]{1,100})"
                  r"(?:/(?:tree|blob)/([^\s/()\[\]<>\"'`#?]+)((?:/[^\s/()\[\]<>\"'`#?]+)*))?", re.I)
NOT_OWNERS = frozenset("""about apps account blog collections contact customer-stories enterprise events explore features
    issues join login logout marketplace models new notifications organizations orgs pricing pulls readme resources
    search security sessions settings signup site solutions sponsors stars team topics trending user-attachments users""".split())

MAX_FILE_BYTES = 100_000
LINKED = {"files": 60, "chars": 48_000, "per_file": 8_000}   # a repo you chose
FOUND = {"files": 20, "chars": 12_000, "per_file": 5_000}    # a repo somebody mentioned
CANDIDATES = 90          # how many mentioned repos to look up; fewer without a token, which allows 60 requests an hour
CANDIDATES_NO_TOKEN = 25

SKIP_DIRS = re.compile(r"(?:^|/)(?:node_modules|vendor|third_party|dist|build|tests?|__tests__|fixtures|\.git|i18n|locales?|translations?|archive)/", re.I)
SKIP_FILES = re.compile(r"(?:^|/)(?:changelog|changes|history|license|licence|code_of_conduct|contributing|contributors|security|"
                        r"authors|notice|third.party[\w-]*|pull_request_template|issue_template)[\w.-]*$"
                        r"|(?:^|/)readme[._-](?!md$|rst$|txt$)[\w-]+\.(?:md|rst)$", re.I)
DOCUMENT = re.compile(r"\.(?:md|mdx|mdc|markdown|rst)$|(?:^|/)(?:readme(?:\.txt)?|\.cursorrules|llms\.txt)$", re.I)
MANIFEST = re.compile(r"^(?:.*/)?(?:package\.json|pyproject\.toml|requirements\.txt|Cargo\.toml|go\.mod)$")


def parse_link(url: str) -> tuple[str, str] | None:
    """("owner/repo", "path inside it") for a GitHub link, or None."""
    m = LINK.search(url)
    if not m or m[1].lower() in NOT_OWNERS:
        return None
    name = m[2].rstrip(".").removesuffix(".git")
    path = unquote(m[4] or "").strip("/").rstrip(".,;:!*_")
    if not name or ".." in path.split("/"):
        return None
    return f"{m[1]}/{name}", path


def find_links(text: str) -> list[str]:
    """Every distinct repo link in a text, in a tidy form."""
    found = {}
    for m in LINK.finditer(text):
        if parsed := parse_link(m.group()):
            repo, path = parsed
            found.setdefault((repo.lower(), path), f"https://github.com/{repo}" + (f"/tree/{m[3]}/{path}" if path else ""))
    return list(found.values())


def priority(path: str, focus: list[str]) -> tuple:
    """What to read first: the part a link pointed at, then the readme, agent instructions, docs, the rest."""
    name, lower = path.rsplit("/", 1)[-1].lower(), path.lower()
    inside = any(path == f or path.startswith(f + "/") for f in focus)
    if name.startswith("readme"):
        kind = 0 if "/" not in path or inside else 3
    elif name in ("skill.md", "agents.md", "claude.md", "gemini.md", "llms.txt", ".cursorrules") or name.endswith(".mdc"):
        kind = 1
    elif re.search(r"(?:^|/)(?:docs?|guides?|commands|agents|prompts|workflows|rules|examples?)/", lower):
        kind = 2
    else:
        kind = 3
    return (not inside and "/" in path if focus else False, kind, path.count("/"), lower)


def describe_manifest(path: str, text: str) -> tuple[str, list[str]]:
    """Names of what a project depends on, and a warning if installing it runs a script."""
    names, risks = [], []
    if path.endswith("package.json"):
        try:
            data = json.loads(text)
            names = [*(data.get("dependencies") or {}), *(data.get("peerDependencies") or {})]
            hooks = [k for k in ("preinstall", "install", "postinstall") if k in (data.get("scripts") or {})]
            if hooks:
                risks.append(f"runs its own script when installed ({', '.join(hooks)})")
        except (ValueError, AttributeError, TypeError):
            pass
    elif path.endswith("requirements.txt"):
        names = re.findall(r"^\s*([A-Za-z][\w.-]*)", text, re.M)
    elif path.endswith("pyproject.toml"):
        block = re.search(r"^dependencies\s*=\s*\[(.*?)^\s*\]", text, re.M | re.S)
        names = re.findall(r"[\"']([A-Za-z][\w.-]*)", block[1]) if block else []
    elif path.endswith("Cargo.toml"):
        block = re.search(r"^\[dependencies\]\s*\n(.*?)(?=^\[|\Z)", text, re.M | re.S)
        names = re.findall(r"^([A-Za-z][\w-]*)\s*=", block[1], re.M) if block else []
    elif path.endswith("go.mod"):
        names = re.findall(r"^\s*(?:require\s+)?([\w.-]+\.[a-z]+/\S+)\s+v", text, re.M)
    names = [n for n in dict.fromkeys(names) if re.fullmatch(r"[@\w./-]{1,60}", n)]
    return (f"Depends on ({path}): {', '.join(names[:30])}" if names else ""), risks


class Repos:
    name = "github"

    def __init__(self):
        self.http = make_session()
        self.files = make_session()  # never carries the token
        self.token = os.getenv("GITHUB_TOKEN", "")
        self.focus: dict[str, set[str]] = {}   # item id -> the folders or files that links pointed at
        self.branch: dict[str, str] = {}

    def _api(self, path: str, **params) -> dict:
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        r = self.http.get(API + path, params=params, headers=headers, timeout=30)
        if r.status_code in (403, 429) and r.headers.get("X-RateLimit-Remaining") == "0":
            raise SourceError("GitHub's hourly request limit was reached. Set GITHUB_TOKEN to raise it.")
        if r.status_code in (404, 451):
            raise SourceError("GitHub has no public repository there.")
        if not r.ok:
            raise SourceError(f"GitHub returned HTTP {r.status_code}.")
        return r.json()

    def _file(self, repo: str, path: str) -> str:
        url = f"{RAW}/{repo}/{quote(self.branch[repo], safe='/')}/{quote(path)}"
        with self.files.get(url, timeout=30, stream=True) as r:
            if not r.ok:
                return ""
            data = b""
            for chunk in r.iter_content(16_384):
                data += chunk
                if len(data) >= MAX_FILE_BYTES:
                    break
        return "" if b"\0" in data else data[:MAX_FILE_BYTES].decode("utf-8", errors="ignore")

    def _look_up(self, repo: str, via: str) -> Item:
        d = self._api(f"/repos/{repo}")
        # A token of yours may open private repos, and this project publishes what it reads.
        if d.get("private") or d.get("visibility", "public") != "public":
            raise SourceError(f"{repo} is private, so it was not read.")
        full = d["full_name"]
        self.branch[full] = d["default_branch"]
        about = check(d.get("description") or "")
        bad = about.hidden + about.orders + about.quoted
        text = " ".join(t for t in ["" if bad else about.text, "Topics: " + ", ".join(d["topics"]) if d.get("topics") else "",
                                    "License: " + ((d.get("license") or {}).get("spdx_id") or "none stated") + ".",
                                    "Archived: no longer maintained." if d.get("archived") else ""] if t)
        return Item(id=f"github:{full.lower()}", source="github", title=full, url=d["html_url"], space="GitHub",
                    created=(d.get("pushed_at") or "").replace("Z", "+00:00"), score=d.get("stargazers_count"),
                    text=text, via=via, warnings=bad, held=bool(bad))

    def link(self, url: str) -> Item:
        parsed = parse_link(url)
        if not parsed:
            raise SourceError(f"Not a GitHub repository link: {url}")
        item = self._look_up(parsed[0], "link")
        if parsed[1]:
            self.focus.setdefault(item.id, set()).add(parsed[1])
        return item

    def hydrate(self, item: Item, comments: int) -> None:
        """Read the documents, unless they turn out to contain an attack."""
        if item.held:
            return self._hold(item, item.warnings)
        repo, size = item.title, LINKED if item.via == "link" else FOUND
        focus = sorted(self.focus.get(item.id, ()))
        tree = self._api(f"/repos/{repo}/git/trees/{quote(self.branch[repo], safe='')}", recursive=1).get("tree", [])
        # Ordinary files only: links (mode 120000) and submodules could lead anywhere.
        paths = [t["path"] for t in tree if t["type"] == "blob" and t["mode"] in ("100644", "100755")]
        wanted = [p for p in paths if DOCUMENT.search(p) and not SKIP_DIRS.search(p) and not SKIP_FILES.search(p)]
        wanted = sorted(wanted, key=lambda p: priority(p, focus))[:size["files"]]
        manifests = sorted((p for p in paths if MANIFEST.match(p) and not SKIP_DIRS.search(p)), key=lambda p: p.count("/"))[:2]

        warnings, documents, held_files = [], [], []
        for path in manifests:
            about, risks = describe_manifest(shown(path), self._file(repo, path))
            warnings += risks
            if about:
                documents.append(("", about))
        for path in wanted:
            if check(re.sub(r"[-_./]", " ", path)).orders:
                return self._hold(item, ["a file name gives orders to an AI"])
            found = check(self._file(repo, path))
            path = shown(path)
            if found.hidden or found.orders:
                return self._hold(item, [f"{path} {why}" for why in found.hidden + found.orders])
            warnings += found.risks
            if found.quoted:  # probably a guide about attacks, but not worth the chance
                held_files.append(path)
            elif found.text:
                documents.append((path, found.text))
        if held_files:
            warnings.append(f"left out {len(held_files)} files that show examples of attacks on AI ({', '.join(held_files[:3])})")
        parts, briefs, used = [item.text, outline(paths)], [], 0
        for path, text in documents:
            body = text if len(text) <= size["per_file"] else text[:size["per_file"]].rsplit("\n", 1)[0] + "\n[shortened]"
            if used + len(body) <= size["chars"]:
                parts.append(f"--- {path} ---\n{body}" if path else body)
                used += len(body)
            elif path.lower().endswith("skill.md") and (m := re.search(r"^description:\s*(.+)$", text, re.M)):
                briefs.append(f"- {path}: {m[1][:200]}")
        if briefs:
            parts.append("Other skills in this repository, by their descriptions:\n" + "\n".join(briefs[:40]))
        item.text = "\n\n".join(p for p in parts if p)
        item.warnings = list(dict.fromkeys(warnings))

    @staticmethod
    def _hold(item: Item, reasons: list[str]) -> None:
        item.held, item.warnings = True, list(dict.fromkeys(reasons))[:5]
        item.text = "[Held back by the safety check, so none of this repository's text is included. Do not recommend it.]"

    # --- finding repos that other items mention ---

    def discover(self, items: list[Item], project: dict, keep: int, days: int | None, problems: list[str]) -> list[Item]:
        """The mentioned repos that fit the subject best, already read."""
        mentioned = mentions(items)
        known = {i.id for i in items if i.source == "github"}
        for repo in list(mentioned):
            if f"github:{repo}" in known or repo == os.getenv("GITHUB_REPOSITORY", "").lower():
                del mentioned[repo]
        if not mentioned or keep <= 0:
            return []
        subject = " ".join([project["name"], project.get("topic", ""), project.get("questions", "")])
        # First pass, from what people wrote around the link. It decides which ones are worth a request.
        limit = CANDIDATES if self.token else CANDIDATES_NO_TOKEN
        fit = fitness(subject, [m["context"] for m in mentioned.values()])
        order = sorted(zip(mentioned, fit), key=lambda p: (-len(mentioned[p[0]]["by"]), -p[1]))[:limit]
        errors: list[str] = []

        def look(repo: str) -> Item | None:
            try:
                return self._look_up(repo, "found")
            except SourceError as e:
                errors.append(str(e))
            except Exception as e:
                errors.append(type(e).__name__)
            return None

        with ThreadPoolExecutor(max_workers=5) as pool:
            found = list(pool.map(look, [repo for repo, _ in order]))
        kept: dict[str, Item] = {}
        for (repo, _), item in zip(order, found):
            if item is None or item.id in known or "Archived:" in item.text or (days and (age_days(item) or 0) > days):
                continue
            item = kept.setdefault(item.id, item)  # two old names can lead to one repo
            item.mentioned_by = sorted({*item.mentioned_by, *mentioned[repo]["by"]})
            self.focus.setdefault(item.id, set()).update(mentioned[repo]["paths"])
        # Second pass, from what the project says about itself. Then read a few more than needed.
        contexts = {f"github:{r}": m["context"] for r, m in mentioned.items()}
        self._score(subject, list(kept.values()), lambda i: f"{i.title} {i.text} {i.text} {contexts.get(i.id, '')}")
        shortlist = sorted(kept.values(), key=lambda i: -i.fit)[:keep + keep // 2]

        def read(item: Item) -> bool:
            try:
                self.hydrate(item, 0)
                return True
            except Exception as e:
                errors.append(str(e) if isinstance(e, SourceError) else type(e).__name__)
                return False

        with ThreadPoolExecutor(max_workers=5) as pool:
            done = [i for i, ok in zip(shortlist, pool.map(read, shortlist)) if ok]
        held = [i for i in done if i.held]
        readable = [i for i in done if not i.held and "\n--- " in i.text]
        # Last pass, now that the documents are known.
        self._score(subject, readable, lambda i: f"{i.title} {i.text[:5000]} {contexts.get(i.id, '')}")
        limited = next((e for e in errors if "limit" in e), None)
        if limited:
            problems.append(f"Some mentioned repositories were not checked. {limited}")
        print(f"  github: {len(mentioned)} repos mentioned, {len(kept)} looked up, {len(readable)} read, {len(held)} held back", flush=True)
        return sorted(readable, key=lambda i: -i.fit)[:keep] + held

    @staticmethod
    def _score(subject: str, items: list[Item], text) -> None:
        for item, fit in zip(items, fitness(subject, [text(i) for i in items])):
            talked = min(1.0, math.log2(1 + len(item.mentioned_by)) / 3)
            stars = min(1.0, math.log10(1 + (item.score or 0)) / 5)
            recent = max(0.0, 1 - (age_days(item) or 0) / 365)
            item.fit = round(100 * (0.6 * fit + 0.15 * talked + 0.15 * stars + 0.10 * recent)) if fit else 0


def fitness(subject: str, texts: list[str]) -> list[float]:
    """How well each text fits the subject, where the best one scores 1."""
    if not texts:
        return []
    target, *vectors = tfidf([subject] + texts)
    scores = [cosine(target, v) for v in vectors]
    best = max(scores) or 1.0
    return [s / best for s in scores]


def mentions(items: list[Item]) -> dict[str, dict]:
    """Which repos the other items link to: by whom, to which part, and what was said around the link."""
    found: dict[str, dict] = {}
    for item in items:
        if item.source == "github":
            continue
        for part in [item.text, item.notes, *item.comments, *item.links]:
            for m in LINK.finditer(part):
                parsed = parse_link(m.group())
                if not parsed:
                    continue
                row = found.setdefault(parsed[0].lower(), {"by": set(), "paths": set(), "context": ""})
                row["by"].add(item.id)
                if parsed[1]:
                    row["paths"].add(parsed[1])
                if len(row["context"]) < 1500:
                    around = part[max(0, m.start() - 200):m.end() + 200]
                    row["context"] += f" {item.title} {re.sub(r'[-_/]', ' ', parsed[0])} {around}"
    return found


def shown(path: str) -> str:
    """A file's path with anything unusual taken out, since its name is written by strangers too."""
    return re.sub(r"[^\w./ @+-]", "", path)[:100]


def outline(paths: list[str]) -> str:
    """A few lines on what the repository holds, in place of its code."""
    kinds = Counter(p.rsplit(".", 1)[-1].lower() for p in paths if re.search(r"\.[A-Za-z0-9]{1,8}$", p))
    folders = Counter(p.split("/", 1)[0] for p in paths if "/" in p)
    safe = [f for f, _ in folders.most_common(20) if re.fullmatch(r"[\w .@-]{1,40}", f)]
    return (f"Holds {len(paths)} files, mostly {', '.join(f'{k} ({n})' for k, n in kinds.most_common(6))}."
            + (f" Top folders: {', '.join(safe)}." if safe else ""))
