"""Decides which videos are worth watching first, and brings in the notes made from watching them.

YouTube often refuses transcripts, so someone (or a model such as Gemini, in its own chat) watches the
videos instead. The notes come back through the app and are kept in projects/<id>/video-notes.json.
"""
from __future__ import annotations

import math

from .common import Item, SourceError, age_days, cosine, tfidf

TRANSCRIPT = "Transcript:\n"
SHORT_CLIP = 90  # seconds


def watched(item: Item) -> str:
    """How the content of a video is known: "notes", "transcript", or "" when it is not."""
    return "notes" if item.notes else "transcript" if TRANSCRIPT in item.text else ""


def importance(items: list[Item], project: dict) -> dict[str, int]:
    """A score from 0 to 100 for each video: mostly how well it fits the subject, then how well it did."""
    videos = [i for i in items if i.source == "youtube"]
    if not videos:
        return {}
    subject = " ".join([project["name"], project.get("topic", ""), project.get("questions", "")])
    # Titles count most. Descriptions are cut short because the rest is mostly links and promotion.
    texts = [f"{v.title} {v.title} {v.title} {v.text.split(TRANSCRIPT)[0][:600]} {' '.join(v.comments)[:1500]}" for v in videos]
    subject_vector, *vectors = tfidf([subject] + texts)
    fit = [cosine(subject_vector, v) for v in vectors]
    best = max(fit) or 1.0

    # Compare each video with its own channel, so big channels do not win on size alone.
    reach: dict[str, list[float]] = {}
    for v in videos:
        reach.setdefault(v.space, []).append(math.log1p(v.views or 0))
    scores = {}
    for v, f in zip(videos, fit):
        peers = reach[v.space]
        low, high = min(peers), max(peers)
        popular = (math.log1p(v.views or 0) - low) / (high - low) if high > low else 0.5
        age = age_days(v)
        recent = 0.5 if age is None else max(0.0, 1 - age / 730)
        score = 0.65 * (f / best) + 0.20 * popular + 0.15 * recent
        if v.via == "link":
            score = max(score, 0.95)  # you chose this one yourself
        if v.seconds and v.seconds < SHORT_CLIP:
            score *= 0.4  # shorts and trailers rarely explain anything
        scores[v.id] = round(100 * min(score, 1))
    return scores


def carry_over(items: list[Item], earlier: list[list[dict]]) -> int:
    """Fill what YouTube refused this time with what earlier runs read, newest run first.
    Returns the number of videos that got something back."""
    gained = set()
    for run in earlier:
        known = {i["id"]: i for i in run}
        for item in items:
            old = known.get(item.id)
            if item.source != "youtube" or not old:
                continue
            spoken = old["text"].partition(TRANSCRIPT)[2]
            if not item.text and old["text"]:
                item.text = old["text"]
                gained.add(item.id)
            elif spoken and TRANSCRIPT not in item.text:
                item.text = f"{item.text}\n\n{TRANSCRIPT}{spoken}"
                gained.add(item.id)
            if not item.comments and old["comments"]:
                item.comments = old["comments"]
                gained.add(item.id)
            for field in ("created", "score", "comment_count", "seconds"):
                if not getattr(item, field):
                    setattr(item, field, old.get(field) or getattr(item, field))
    return len(gained)


def apply_notes(items: list[Item], notes: dict, youtube, problems: list[str]) -> list[Item]:
    """Attach saved notes, and bring back any noted video that this collection did not find."""
    by_id = {i.id: i for i in items}
    lost = 0
    for video, note in notes.items():
        item = by_id.get(f"youtube:{video}")
        if item is None:
            try:
                item = youtube.link(f"https://www.youtube.com/watch?v={video}")
            except SourceError:
                lost += 1
                continue
            item.via = "space"
            items.append(item)
        item.notes = note["text"]
    if lost:
        problems.append(f"{lost} videos with saved notes could not be opened again, so their notes were not used this time.")
    return items
