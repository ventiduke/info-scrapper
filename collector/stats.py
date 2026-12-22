"""Counts. Everything here is computed from the collected text, never estimated by Claude."""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import date, timedelta

from .common import STOPWORDS, URL, Item, tokens

MAX_BUCKETS = 24


def count_mentions(items: list[Item], names: list[dict]) -> list[dict]:
    """How many items, and how many times, each name comes up. Aliases count as the same name."""
    texts = [URL.sub(" ", i.full_text()) for i in items]  # a name inside a link is not a mention
    rows = []
    for entry in names:
        forms = {f.strip() for f in [entry["name"], *entry.get("aliases", [])] if f.strip()}
        if not forms:
            continue
        # Short names such as "R" or "Go" must match their exact case, or they match ordinary words.
        parts = [re.escape(f) if len(f) <= 3 else f"(?i:{re.escape(f)})" for f in sorted(forms, key=len, reverse=True)]
        pattern = re.compile(rf"(?<!\w)(?:{'|'.join(parts)})(?!\w)")
        hits = [len(pattern.findall(t)) for t in texts]
        if sum(hits):
            rows.append({"name": entry["name"], "category": entry.get("category", ""),
                         "items": sum(1 for h in hits if h), "mentions": sum(hits)})
    return sorted(rows, key=lambda r: (-r["items"], -r["mentions"], r["name"].lower()))


NAME = re.compile(r"(?<![.!?:\n•*#>\"“-]\s)(?<!^)(?<![\w/@.])([A-Z][\w+#]*(?:[ -][A-Z0-9][\w+#.]*\w){0,2})", re.M)


def guess_names(items: list[Item], limit: int = 40) -> list[dict]:
    """Names spotted by their capital letters. Used until Claude has named what matters."""
    found_in: dict[str, set[int]] = defaultdict(set)
    spelling: dict[str, Counter] = defaultdict(Counter)
    lower = Counter()
    for n, item in enumerate(items):
        text = item.full_text()
        lower.update(re.findall(r"\b[a-z][\w+#]*\b", text))
        for sentence_body in [item.text, *item.comments]:
            for name in NAME.findall(sentence_body):
                key = name.lower()
                shouting = name.isupper() and len(name) > 5
                if len(name) > 2 and not shouting and not all(w in STOPWORDS for w in key.split()):
                    found_in[key].add(n)
                    spelling[key][name] += 1
    names = [k for k in found_in if len(found_in[k]) >= 2 and lower[k] <= sum(spelling[k].values())]
    names.sort(key=lambda k: -len(found_in[k]))
    return [{"name": spelling[k].most_common(1)[0][0]} for k in names[:limit]]


def common_terms(items: list[Item], limit: int = 30) -> list[dict]:
    """Words and two-word phrases by the number of items that use them."""
    df: Counter = Counter()
    for item in items:
        terms = set()
        for part in [item.title, item.text, *item.comments]:
            words = tokens(part)
            terms.update(words)
            terms.update(f"{a} {b}" for a, b in zip(words, words[1:]) if a != b)
        df.update(terms)
    floor = max(2, len(items) // 20)
    phrases = {t: n for t, n in df.items() if " " in t and n >= floor}
    kept = {}
    for term, n in df.items():
        if n < floor:
            continue
        # Drop a word that nearly always appears inside one phrase that is already listed.
        if " " not in term and any(term in p.split() and m >= 0.8 * n for p, m in phrases.items()):
            continue
        kept[term] = n
    top = sorted(kept.items(), key=lambda p: (-p[1], p[0]))[:limit]
    return [{"term": t, "items": n} for t, n in top]


def timeline(items: list[Item]) -> dict:
    """Items per week when they span four months or less, otherwise per month."""
    items = [i for i in items if i.source != "github"]  # a repo's date is its last change, not when it was posted
    days = sorted(date.fromisoformat(i.created[:10]) for i in items if i.created)
    if not days:
        return {"unit": "month", "buckets": [], "older": 0, "undated": len(items)}
    weekly = (days[-1] - days[0]).days <= 120
    if weekly:
        start = lambda d: d - timedelta(days=d.weekday())
        step = lambda d: d + timedelta(days=7)
    else:
        start = lambda d: d.replace(day=1)
        step = lambda d: (d + timedelta(days=32)).replace(day=1)
    counts = Counter(start(d) for d in days)
    buckets, d = [], start(days[0])
    while d <= days[-1]:
        buckets.append({"start": d.isoformat(), "items": counts[d]})
        d = step(d)
    older = sum(b["items"] for b in buckets[:-MAX_BUCKETS])
    return {"unit": "week" if weekly else "month", "buckets": buckets[-MAX_BUCKETS:],
            "older": older, "undated": len(items) - len(days)}


def build_stats(items: list[Item], entities: list[dict] | None, watch: list[str]) -> dict:
    names = entities if entities else guess_names(items)
    spellings = {s.lower(): e for e in reversed(names) for s in [*e.get("aliases", []), e["name"]]}
    watched = {}  # a watched name takes the spelling and aliases Claude found for it, so it is counted once
    for w in watch:
        entry = {**spellings.get(w.lower(), {"name": w}), "category": "Watched"}
        watched.setdefault(entry["name"].lower(), entry)
    names = [*watched.values(), *(e for e in names if e["name"].lower() not in watched)]
    return {
        "items": len(items),
        "comments": sum(len(i.comments) for i in items),
        "words": sum(len(i.full_text().split()) for i in items),
        "by_source": [{"name": k, "items": n} for k, n in Counter(i.source for i in items).most_common()],
        "by_space": [{"name": k, "items": n} for k, n in Counter(i.space for i in items if i.space and i.source != "github").most_common(15)],
        "timeline": timeline(items),
        "mentions": count_mentions(items, names)[:40],
        "mentions_from": "claude" if entities else "capital letters",
        "terms": common_terms(items),
    }
