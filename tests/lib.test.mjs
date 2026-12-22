import test from "node:test";
import assert from "node:assert/strict";
import { detectSource, parseVideoNotes, renderMarkdown, safeUrl, slugify, splitFrontmatter, videoRequest } from "../assets/lib.js";

test("sources are recognised from what people paste", () => {
  const cases = {
    "r/espresso": ["subreddit", "r/espresso"],
    "https://www.reddit.com/r/espresso/top/?t=year": ["subreddit", "r/espresso"],
    "reddit.com/r/espresso": ["subreddit", "r/espresso"],
    "https://old.reddit.com/r/x1/comments/abc/title/": ["reddit_post"],
    "https://redd.it/abc123": ["reddit_post"],
    "https://www.reddit.com/r/x1/s/AbCd": ["reddit_post"],
    "@JamesHoffmann": ["youtube_channel", "@JamesHoffmann"],
    "https://www.youtube.com/@JamesHoffmann/videos": ["youtube_channel", "@JamesHoffmann"],
    "https://youtu.be/mKqDoEfcEC4": ["youtube_video"],
    "https://www.youtube.com/watch?v=mKqDoEfcEC4&t=3": ["youtube_video"],
    "https://news.ycombinator.com/item?id=1": ["hn_item"],
    "https://example.com/post": ["web"],
    "best budget grinder": ["search", "best budget grinder"],
    "javascript:alert(1)": ["search"],
  };
  for (const [input, [type, value]] of Object.entries(cases)) {
    const found = detectSource(input);
    assert.equal(found.type, type, input);
    if (value) assert.equal(found.value, value, input);
  }
  assert.equal(detectSource("   "), null);
});

test("project ids match what the collector accepts", () => {
  assert.equal(slugify("  Café & Crème: 2026!  "), "cafe-creme-2026");
  assert.equal(slugify("???"), "");
  assert.match(slugify("x".repeat(49) + " yz"), /^[a-z0-9][a-z0-9-]{0,59}$/);
});

test("hostile text cannot become markup", () => {
  const hostile = [
    "<img src=x onerror=alert(1)>", "[x](javascript:alert(1))", '[x](https://a.test/"onmouseover="alert(1))',
    "`<script>alert(1)</script>`", "# <b>x</b>", "| <i>a</i> | b |\n|---|---|\n| <script>1</script> | 2 |",
    "```\n</code></pre><script>1</script>\n```", "- <svg onload=alert(1)>", "> <iframe>", "[<img src=x>](https://a.test)", "\u00000\u0000",
  ];
  for (const text of hostile) {
    const html = renderMarkdown(text);
    assert.doesNotMatch(html, /<(img|script|svg|iframe|b|i)\b/i, text);
    assert.doesNotMatch(html, /href="(?!https?:)/i, text);
    assert.doesNotMatch(html, /"\s*onmouseover=/i, text);
  }
  assert.equal(safeUrl("data:text/html,x"), "");
});

test("reports render as expected", () => {
  assert.equal(renderMarkdown("Hi **bold** and *it* with `a*b*c` snake_case_name"),
    "<p>Hi <strong>bold</strong> and <em>it</em> with <code>a*b*c</code> snake_case_name</p>");
  assert.match(renderMarkdown("x [#3](https://a.test/?a=1&b=2)"), /<a class="cite" href="https:\/\/a\.test\/\?a=1&#38;b=2"[^>]*>3<\/a>/);
  assert.equal(renderMarkdown("1. a\n\n2. b\n   - c\n   - d\n3. e"), "<ol><li>a</li><li>b<ul><li>c</li><li>d</li></ul></li><li>e</li></ol>");
  assert.equal(renderMarkdown("- a\n  more\n- b\n\ntext"), "<ul><li>a more</li><li>b</li></ul>\n<p>text</p>");
  assert.match(renderMarkdown("1. a\n   ```\n   code\n   ```\n2. b"), /<ol><li>a<pre><code>code<\/code><\/pre><\/li><li>b<\/li><\/ol>/);
  assert.match(renderMarkdown("| a | b |\n|---|:-:|\n| 1 | 2 |"), /<th>a<\/th><th>b<\/th>.*<td>1<\/td><td>2<\/td>/s);
});

test("a skill's frontmatter is split off", () => {
  assert.deepEqual(splitFrontmatter("---\nname: x\n---\n\n# Hi"), { frontmatter: "name: x", body: "\n# Hi" });
  assert.equal(splitFrontmatter("# Hi").frontmatter, "");
});

const VIDEOS = [
  { id: "youtube:mKqDoEfcEC4", title: "One", space: "Chan", seconds: 390, url: "https://www.youtube.com/watch?v=mKqDoEfcEC4" },
  { id: "youtube:-Dawh_UKiOg", title: "Two", space: "Chan", seconds: 9000, url: "https://www.youtube.com/watch?v=-Dawh_UKiOg" },
];
const LONG = "useful detail ".repeat(60);

test("the message for Gemini carries the instructions only when needed", () => {
  const project = { name: "N", topic: "T", questions: "Why?\n\nHow?" };
  const short = videoRequest(project, VIDEOS);
  assert.match(short, /youtube-video-notes skill/);
  assert.match(short, /- Why\?\n- How\?\n/);
  assert.match(short, /1\. id mKqDoEfcEC4 \| One \| Chan \| 6:30\n {3}https/);
  assert.match(short, /2\. id -Dawh_UKiOg \| Two \| Chan \| 2:30:00/);
  const full = videoRequest(project, VIDEOS, "---\nname: x\n---\n\n# Rules here");
  assert.ok(full.startsWith("# Rules here") && !full.includes("name: x"));
});

test("Gemini's answer is split per video, whatever its formatting", () => {
  const answer = `Sure!\r\n**=== VIDEO mKqDoEfcEC4 ===**\r\nTitle: One\nWatched: full\n${LONG} [6:12]\n=== END ===\n\n### VIDEO: -Dawh\\_UKiOg\nWatched: partly\n${LONG} [1:02:03]`;
  const { notes, rejected } = parseVideoNotes(answer, VIDEOS);
  assert.deepEqual(Object.keys(notes), ["mKqDoEfcEC4", "-Dawh_UKiOg"]);
  assert.deepEqual(rejected, []);
  assert.ok(notes.mKqDoEfcEC4.startsWith("Title: One") && notes.mKqDoEfcEC4.endsWith("[6:12]"));
});

test("unwatched, invented, thin or foreign notes are turned away", () => {
  const block = (id, body) => `=== VIDEO ${id} ===\n${body}\n=== END ===\n`;
  const why = (id, body) => { const r = parseVideoNotes(block(id, body), VIDEOS); assert.deepEqual(r.notes, {}); return r.rejected[0].why; };
  assert.match(why("mKqDoEfcEC4", "**Watched:** no, the link did not open"), /could not watch/);
  assert.match(why("mKqDoEfcEC4", `${LONG} [14:20]`), /after the video ends \(6:30\)/);
  assert.match(why("mKqDoEfcEC4", "Watched: full\nNice video."), /too short/);
  assert.match(why("AAAAAAAAAAA", LONG), /not in the project/);
  assert.deepEqual(parseVideoNotes("no notes here", VIDEOS), { notes: {}, rejected: [] });
});

test("GitHub repos are told apart from other GitHub pages", () => {
  const url = "https://github.com/cursor/plugins/tree/main/pstack/skills";
  assert.deepEqual(detectSource(url), { type: "repo", value: url });
  assert.equal(detectSource("github.com/a/b").type, "repo");
  assert.equal(detectSource("https://github.com/topics/gamedev").type, "web");
  assert.equal(detectSource("https://github.com/cursor").type, "web");
});
