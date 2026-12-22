# Plan

## Goal

Pick a subject, point at some sources, and get back a readable summary, a how-to guide, a
draft Claude skill, and counts of what people mention most.

## How it fits together

```
Browser app (GitHub Pages)
   | saves projects/<id>/project.json, starts a run (GitHub API, your token)
   v
GitHub Actions  ->  collector (Python)  ->  Claude  ->  commits results to projects/<id>/
   ^                                                        |
   +------------------ app reads the results ---------------+
```

GitHub Pages can only serve static files, and Reddit and YouTube refuse requests made
directly from a web page. So the page is the control panel and GitHub Actions does the work.
The same collector also runs on your own computer.

## Decisions

| Decision | Why |
|---|---|
| Projects and results are files in the repo | No database or server to run; git keeps the history |
| Reddit only through its official API | Anonymous access returns 403. New API apps need Reddit's approval |
| YouTube uses the Data API if there is a key, `yt-dlp` if not | YouTube often blocks keyless requests from cloud servers |
| Usernames are never stored, and only short excerpts are committed | The repo is public |
| Full text lives in `corpus/` (git-ignored), or a 14-day run artifact | Needed for analysis, not for display |
| Claude names the things worth counting; code does the counting | Counts are exact and repeatable |
| Report citations are checked against the collected items | A citation that points at nothing is removed |
| Analysis runs by API key or by Claude Code | The API is billed per run; the skill uses an existing plan |

## Phases

1. **Working loop (this version).** Create a project, collect, analyse, read results.
   Sources: Reddit, YouTube, Hacker News, any web page. "Find similar" from example links.
2. **Better selection.** Let Claude screen items for relevance and suggest new sources;
   approve or reject similar links before they are used.
3. **Over time.** Scheduled runs, "what changed since last time", trend charts.
4. **More sources.** RSS, podcasts, GitHub discussions, Stack Overflow.

## Borrowed from the older code

- `old_reddit.py`: the "posts plus top comments" document shape. Its BERTopic clustering was
  left out, because Claude does that job without a multi-gigabyte install.
- `lemonsqueeze`: separate collect / extract / link steps, and matching names on word
  boundaries. Its stock and author-scoring parts do not apply here.
