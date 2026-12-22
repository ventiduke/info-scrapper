"""Finds more items like the example links a project gives."""
from __future__ import annotations

import math
from collections import Counter

from .common import Item, SourceError, cosine, tfidf, tokens

PER_SEARCH = 15
MIN_SIMILARITY = 0.08


def build_query(seed: Item, topic: str = "", size: int = 4) -> str:
    """The few words that best identify an item, in the order it uses them."""
    title, body, wanted = tokens(seed.title), Counter(tokens(seed.text)), set(tokens(topic))
    scores = {}
    for term in dict.fromkeys(title + [t for t, n in body.most_common(20) if n > 2]):
        scores[term] = 3 * (term in title) + math.log1p(body[term]) + 2 * (term in wanted)
    best = set(sorted(scores, key=scores.get, reverse=True)[:size])
    return " ".join(t for t in scores if t in best)


def find_similar(seeds: list[Item], topic: str, readers: list, known: set[str], days: int | None,
                 keep: int, problems: list[str]) -> list[Item]:
    """Search every reader for each seed, then keep the closest matches."""
    pairs: list[tuple[Item, Item]] = []
    seen = set(known)
    for seed in seeds:
        query = build_query(seed, topic)
        if not query:
            continue
        for reader in readers:
            try:
                hits = reader.search(query, PER_SEARCH, days)
            except SourceError as e:
                problems.append(f"Looking for links similar to “{seed.title[:60]}”: {e}")
                continue
            words = set(query.split())
            for hit in hits:
                # One shared word is a coincidence; ask for two before calling it similar.
                shared = words & set(tokens(hit.title + " " + hit.text))
                if hit.id not in seen and len(shared) >= min(2, len(words)):
                    seen.add(hit.id)
                    pairs.append((seed, hit))
    if not pairs:
        return []
    vectors = tfidf([s.title + " " + s.text[:4000] for s in seeds] + [h.title + " " + h.text[:4000] for _, h in pairs])
    seed_vectors = {s.id: v for s, v in zip(seeds, vectors)}
    ranked: dict[str, list[tuple[float, Item]]] = {}
    for (seed, hit), vector in zip(pairs, vectors[len(seeds):]):
        score = cosine(seed_vectors[seed.id], vector)
        if score >= MIN_SIMILARITY:
            hit.via, hit.similar_to = "similar", seed.url
            ranked.setdefault(seed.id, []).append((score, hit))
    return [hit for group in ranked.values() for _, hit in sorted(group, key=lambda p: -p[0])[:keep]]
