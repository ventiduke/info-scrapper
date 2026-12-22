"""Offline tests: nothing here touches the network."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import anthropic
import pytest

from collector import analyze, pipeline, stats
from collector.common import Item, SourceError, project_dir
from collector.reddit import Reddit, post_id
from collector.similar import build_query, find_similar
from collector.videos import apply_notes, carry_over, importance, watched
from collector.youtube import channel_url, video_id


def item(n, title="T", text="", source="web", **extra):
    return Item(id=f"{source}:{n}", source=source, title=title, url=f"https://x.test/{n}", text=text, **extra)


class FakeReader:
    def __init__(self, name, results=(), error=None):
        self.name, self.results, self.error, self.transcript_failures = name, list(results), error, 0

    def _give(self, *_):
        if self.error:
            raise self.error
        return self.results

    space = search = _give

    def link(self, url):
        return self._give()[0]

    def hydrate(self, item, comments):
        pass


def test_link_parsing():
    assert video_id("https://youtu.be/mKqDoEfcEC4?t=3") == "mKqDoEfcEC4"
    assert video_id("https://www.youtube.com/watch?app=desktop&v=mKqDoEfcEC4") == "mKqDoEfcEC4"
    assert video_id("https://www.youtube.com/@anthropic-ai") is None
    assert channel_url("@anthropic-ai") == channel_url("https://www.youtube.com/@anthropic-ai/videos")
    assert post_id("https://old.reddit.com/r/x/comments/1abcd2/some_title/") == "1abcd2"
    assert post_id("https://www.reddit.com/r/x/") is None


@pytest.mark.parametrize("bad", ["../etc", "A", "", "a/b", "-a", "a" * 61])
def test_project_id_cannot_leave_the_folder(bad):
    with pytest.raises(SystemExit):
        project_dir(bad)


def test_mentions_are_exact():
    items = [item(1, text="Cursor is fine. cursor again. https://cursor.com/cursor"), item(2, text="precursor", comments=["VS Code, VSCode"]),
             item(3, text="Go home. I go. R and r.")]
    rows = {r["name"]: r for r in stats.count_mentions(items, [
        {"name": "Cursor"}, {"name": "VS Code", "aliases": ["VSCode"]}, {"name": "Go"}, {"name": "R"}, {"name": "Zed"}])}
    assert (rows["Cursor"]["items"], rows["Cursor"]["mentions"]) == (1, 2)
    assert (rows["VS Code"]["items"], rows["VS Code"]["mentions"]) == (1, 2)
    assert rows["Go"]["mentions"] == 1 and rows["R"]["mentions"] == 1
    assert "Zed" not in rows


def test_mentions_count_overlapping_aliases_once():
    rows = stats.count_mentions([item(1, text="Claude Code rocks")], [{"name": "Claude", "aliases": ["Claude Code"]}])
    assert rows[0]["mentions"] == 1


def test_timeline_fills_gaps_and_switches_unit():
    t = stats.timeline([item(1, created="2026-01-05T00:00:00+00:00"), item(2, created="2026-01-20T00:00:00+00:00"), item(3)])
    assert t["unit"] == "week" and [b["items"] for b in t["buckets"]] == [1, 0, 1] and t["undated"] == 1
    t = stats.timeline([item(1, created="2020-01-05T00:00:00+00:00"), item(2, created="2026-01-20T00:00:00+00:00")])
    assert t["unit"] == "month" and len(t["buckets"]) == stats.MAX_BUCKETS and t["older"] == 1


def test_citations_are_linked_and_checked():
    text, bad = pipeline.link_citations("A [#1]. B [#2, #9]. arr[0] [1]", ["https://x.test/a_(b)", "https://x.test/2"])
    assert text == "A [#1](https://x.test/a_%28b%29). B [#2](https://x.test/2). arr[0] [1]"
    assert bad == 1
    assert pipeline.link_citations(text, ["https://x.test/other"])[0] == text  # finishing twice changes nothing


def test_corpus_reports_what_it_left_out(monkeypatch):
    monkeypatch.setattr(pipeline, "CORPUS_CHARS", 1500)
    monkeypatch.setattr(pipeline, "ITEM_CAPS", (1000,))
    text, coverage = pipeline.build_corpus([item(1, text="a" * 5000), item(2, text="b" * 900), item(3, text="c")])
    assert coverage == {"items_read": 2, "items_left_out": 1, "items_shortened": 1}
    assert "=== #1 " in text and "=== #2 " not in text and "=== #3 " in text


def test_ranking_keeps_links_first_and_mixes_sources():
    items = [item(1, source="reddit", score=900), item(2, source="reddit", score=800),
             item(3, source="youtube", score=5), item(4, source="web", score=0, via="link")]
    for i in items[:3]:
        i.via = "search"
    assert [i.id for i in pipeline.rank(items)] == ["web:4", "reddit:1", "youtube:3", "reddit:2"]


def test_public_items_hold_no_comments_or_full_text():
    public = item(1, text="word " * 500, comments=["secret comment"]).public()
    assert "comments" not in public and "text" not in public and public["comments_read"] == 1
    assert len(public["excerpt"]) < 300 and "secret" not in json.dumps(public)


def test_similar_ignores_coincidences():
    seed = item(1, title="Sourdough starter hydration", text="starter hydration flour water " * 5)
    good = item(2, title="My sourdough starter at 80% hydration")
    weak = item(3, title="Hydration tips for marathon runners")
    assert "sourdough" in build_query(seed)
    found = find_similar([seed], "", [FakeReader("web", [good, weak, seed])], {seed.id}, None, 5, [])
    assert [f.id for f in found] == ["web:2"] and found[0].similar_to == seed.url


def test_one_broken_source_does_not_stop_the_rest(monkeypatch):
    monkeypatch.delenv("REDDIT_CLIENT_ID", raising=False)
    readers = {"reddit": Reddit(), "youtube": FakeReader("youtube", error=ValueError("boom")),
               "hackernews": FakeReader("hackernews", [item(1, source="hackernews"), item(2, source="hackernews")]),
               "web": FakeReader("web", error=SourceError("gone"))}
    problems = []
    found = pipeline.gather({"sources": [
        {"type": "subreddit", "value": "r/x"}, {"type": "youtube_channel", "value": "@x"},
        {"type": "web", "value": "https://x.test"}, {"type": "search", "value": "q", "where": ["hackernews"]}]},
        readers, problems)
    assert len(found) == 1  # two posts with the same title are one repost
    assert len(problems) == 3 and "API credentials" in " ".join(problems)


def test_old_items_are_dropped_but_links_are_kept():
    old = item(1, title="Old", source="hackernews", created="2001-01-01T00:00:00+00:00")
    readers = {"hackernews": FakeReader("hackernews", [old])}
    search = {"type": "search", "value": "q", "where": ["hackernews"]}
    assert pipeline.gather({"sources": [search]}, readers, []) == []
    assert len(pipeline.gather({"sources": [{"type": "hn_item", "value": "u"}]}, readers, [])) == 1


def test_dates_that_arrive_late_still_count():
    old = dict(created="2001-01-01T00:00:00+00:00")
    items = [item(1, via="space", **old), item(2, via="link", **old), item(3, via="space")]
    kept = pipeline.drop_late_dates(items, 365, problems := [])
    assert [i.id for i in kept] == ["web:2", "web:3"] and "1 items came without a date" in problems[0]
    assert len(pipeline.drop_late_dates(items, None, [])) == 3


# --- the Claude request, against a stand-in for the API ---

class FakeClaude(BaseHTTPRequestHandler):
    replies, requests = [], []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeClaude.requests.append((body, self.headers))
        reply = FakeClaude.replies.pop(0)
        if isinstance(reply, int):
            out = json.dumps({"type": "error", "error": {"type": "authentication_error", "message": "no"}}).encode()
            self.send_response(reply)
            self.send_header("Content-Type", "application/json")
        else:
            stop, text = reply
            usage = {"input_tokens": 100, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 0, "output_tokens": 1}
            events = [
                {"type": "message_start", "message": {"id": "m", "type": "message", "role": "assistant", "content": [],
                                                      "model": body["model"], "stop_reason": None, "stop_sequence": None, "usage": usage}},
                {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
                {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}},
                {"type": "content_block_stop", "index": 0},
                {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 500}},
                {"type": "message_stop"}]
            out = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *_):
        pass


@pytest.fixture
def claude():
    server = HTTPServer(("127.0.0.1", 0), FakeClaude)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    FakeClaude.replies, FakeClaude.requests = [], []
    yield anthropic.Anthropic(api_key="test", base_url=f"http://127.0.0.1:{server.server_port}", max_retries=0)
    server.shutdown()


GOOD = ("end_turn", json.dumps({"title": "S", "markdown": "Hi [#1]", "entities": []}))
PROJECT = {"name": "N", "topic": "T", "outputs": ["guide", "summary"], "questions": "Why?"}


def test_requests_share_one_cached_corpus(claude):
    FakeClaude.replies = [GOOD, GOOD, GOOD]
    documents, summary = analyze.analyze(PROJECT, "CORPUS", problems := [], claude)
    assert list(documents) == ["summary", "guide", "questions"] and problems == []
    bodies = [b for b, _ in FakeClaude.requests]
    for b in bodies:  # everything up to the cache mark must be identical
        assert (b["system"], b["output_config"], b["messages"][0]["content"][0]) == \
               (bodies[0]["system"], bodies[0]["output_config"], bodies[0]["messages"][0]["content"][0])
        assert b["model"] == "claude-opus-5-6" and b["fallbacks"] == "default"
    assert "Why?" in bodies[2]["messages"][0]["content"][1]["text"]
    assert summary["output_tokens"] == 1500 and summary["estimated_cost_usd"] == round((300 * 4 + 3000 * 5 + 1500 * 20) / 1e6, 2)


def test_a_failed_report_is_explained_and_the_rest_continue(claude):
    FakeClaude.replies = [("refusal", ""), GOOD, ("end_turn", "not json")]
    documents, _ = analyze.analyze(PROJECT, "C", problems := [], claude)
    assert list(documents) == ["guide"] and "refusal" in problems[0] and "expected format" in problems[1]


def test_a_bad_key_stops_at_once(claude):
    FakeClaude.replies = [401]
    documents, _ = analyze.analyze(PROJECT, "C", problems := [], claude)
    assert documents == {} and len(FakeClaude.requests) == 1 and "API key" in problems[0]


def test_transcripts_are_kept_and_a_refusal_ends_the_attempts(monkeypatch, tmp_path):
    import youtube_transcript_api as yta
    from youtube_transcript_api._errors import IpBlocked

    from collector import youtube
    monkeypatch.setattr(youtube, "CORPUS", tmp_path)
    monkeypatch.setattr(youtube.time, "sleep", lambda _: None)
    asked = []

    class Api:
        def fetch(self, vid, languages):
            asked.append(vid)
            if vid != "good":
                raise IpBlocked(vid)
            return [type("Snippet", (), {"text": "hello"})()]

    monkeypatch.setattr(yta, "YouTubeTranscriptApi", Api)
    reader = youtube.YouTube()
    assert [reader._transcript(v) for v in ("good", "good", "a", "b", "good")] == ["hello", "hello", "", "", "hello"]
    assert asked == ["good", "a"] and reader.transcript_failures == 2


# --- videos ---

def video(n, title, **extra):
    return item(n, title=title, **{"source": "youtube", "space": "Chan", "via": "space", **extra})


def test_the_most_relevant_videos_come_first():
    items = [video(1, "Parallax scrolling in canvas", views=900000), video(2, "My AI game workflow with Claude", views=1000),
             video(3, "AI game workflow teaser", views=1000, seconds=30), video(4, "Selling games on Steam", views=5000), item(5)]
    scores = importance(items, {"name": "AI games", "topic": "best AI workflow for games"})
    assert max(scores, key=scores.get) == "youtube:2" and scores["youtube:3"] < scores["youtube:2"]
    assert "web:5" not in scores and all(0 <= s <= 100 for s in scores.values())


def test_notes_reach_the_corpus_but_not_the_public_list():
    items = [video(1, "Popular", score=999), video(2, "Noted")]
    reader = FakeReader("youtube", [video(3, "Gone from the channel")])
    items = apply_notes(items, {"2": {"text": "They used Blender."}, "3": {"text": "Older notes."}}, reader, problems := [])
    ranked = pipeline.rank(items)
    assert {i.id for i in ranked[:2]} == {"youtube:2", "youtube:3"} and problems == []
    corpus, _ = pipeline.build_corpus(ranked)
    assert "Notes from watching the video:\nThey used Blender." in corpus
    assert "Blender" not in json.dumps(items[1].public()) and watched(items[1]) == "notes" and watched(items[0]) == ""
    assert stats.count_mentions(items, [{"name": "Blender"}])[0]["items"] == 1


def test_a_noted_video_that_cannot_be_reopened_is_reported():
    items = apply_notes([], {"9": {"text": "x"}}, FakeReader("youtube", error=SourceError("blocked")), problems := [])
    assert items == [] and "1 videos with saved notes" in problems[0]


def test_refresh_adds_notes_and_keeps_the_rest(monkeypatch, tmp_path):
    from collector import common
    monkeypatch.setattr(common, "PROJECTS", tmp_path / "projects")
    monkeypatch.setattr(pipeline, "PROJECTS", tmp_path / "projects")
    monkeypatch.setattr(pipeline, "CORPUS", tmp_path / "corpus")
    folder = tmp_path / "projects" / "p"
    common.write_json(folder / "project.json", {"name": "P", "sources": []})
    common.write_json(folder / "run.json", {"started": "2026-01-01T00:00:00+00:00", "problems": ["old"], "ok": True})
    items = [video(1, "One", score=5), video(2, "Two")]
    pipeline.save_collection("p", {"name": "P"}, items, {}, "2026-01-01T00:00:00+00:00")
    common.write_json(folder / "video-notes.json", {"2": {"text": "Seen."}})
    result = pipeline.refresh("p")
    public = common.read_json(folder / "items.json")
    assert [(i["id"], i["watched"]) for i in public] == [("youtube:2", "notes"), ("youtube:1", "")]
    assert result["problems"] == ["old"] and public[0]["first_seen"].startswith("2026-01-01")
    assert pipeline.finish("p")["items"] == 2


def test_video_lengths():
    from collector.youtube import _seconds
    assert [_seconds(d) for d in ("PT1H2M3S", "PT45S", "P1DT1S", "P0D", "")] == [3723, 45, 86401, 0, None]


def test_a_refused_video_keeps_what_earlier_runs_read():
    refused, fresh, post = video(1, "A", text="", seconds=60), video(2, "B", text="New"), item(3, text="", source="reddit")
    older = [{"id": "youtube:1", "text": "Old\n\nTranscript:\nhello", "comments": ["c"], "created": "2026-01-01T00:00:00+00:00", "score": 4},
             {"id": "youtube:2", "text": "Stale\n\nTranscript:\nspoken", "comments": []},
             {"id": "reddit:3", "text": "deleted since", "comments": ["x"]}]
    assert carry_over([refused, fresh, post], [[{**older[0], "text": "Newer"}], older]) == 2
    assert refused.text == "Newer\n\nTranscript:\nhello" and refused.comments == ["c"] and refused.seconds == 60
    assert fresh.text == "New\n\nTranscript:\nspoken" and post.text == "" and post.comments == []


def test_keyless_youtube_stops_after_repeated_refusals(monkeypatch):
    from collector import youtube
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    calls = []

    def refuse(self, *a, **k):
        calls.append(1)
        raise youtube.Refused("no")
    monkeypatch.setattr(youtube.YouTube, "_ytdlp", refuse)
    reader = youtube.YouTube()
    for n in range(12):
        with pytest.raises(SourceError):
            reader.hydrate(video(n, "x"), 5)
    assert len(calls) == youtube.MAX_REFUSALS


def test_earlier_runs_come_newest_first(monkeypatch, tmp_path):
    from collector import common
    monkeypatch.setattr(pipeline, "CORPUS", tmp_path / "corpus")
    monkeypatch.setattr(pipeline, "EARLIER", tmp_path / "earlier")
    for run in ("9", "10"):
        common.write_json(tmp_path / "earlier" / run / "p.json", [{"id": run}])
    common.write_json(tmp_path / "earlier" / "11" / "other.json", [{"id": "no"}])
    assert pipeline.earlier_runs("p") == [[{"id": "10"}], [{"id": "9"}]]


def test_a_watched_name_is_counted_once_with_the_spellings_claude_found():
    items = [item(1, text="Hunyuan 3D is cheap"), item(2, text="hunyuan again"), item(3, text="Godot")]
    found = [{"name": "Hunyuan 3D", "aliases": ["Hunyuan"], "category": "3D generator"}]
    rows = stats.build_stats(items, found, ["hunyuan", "godot"])["mentions"]
    assert [(r["name"], r["items"]) for r in rows] == [("Hunyuan 3D", 2), ("godot", 1)]


def test_saved_notes_answer_the_warning_about_refused_transcripts():
    items = [video(1, "A", notes="Seen."), video(2, "B")]
    old = [pipeline.unwatched_problem(2), "Something else"]
    assert pipeline.recheck_transcripts(old, items) == [pipeline.unwatched_problem(1), "Something else"]
    assert pipeline.recheck_transcripts(old, items[:1]) == ["Something else"]
