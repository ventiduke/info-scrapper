# Info Scrapper

Pick a subject, point it at some sources, and get back a summary, a practical guide, a draft
Claude skill, and counts of what people mention most.

**Open the app:** https://ventiduke.github.io/info-scrapper/

It reads Reddit, YouTube (descriptions, comments, and what is said when it can), Hacker News, public GitHub repos and any web page.
The app runs on GitHub Pages; the collecting happens in GitHub Actions, or on your own computer.
[docs/PLAN.md](docs/PLAN.md) explains the design and what comes next.

## Set up

1. Open the app, choose **Connect GitHub**, and follow the steps there to make a token.
2. Add the [keys](#keys) you want.
3. Choose **New project**, paste sources one per line, then **Save and run**.

| You type | It collects |
|---|---|
| `r/espresso` | Top posts in a subreddit, or only those about some words |
| `@JamesHoffmann` or a channel link | A YouTube channel's videos |
| A link to a post, video or page | That item. Tick **Also find similar links** to use it as an example |
| A link to a GitHub repo, or a folder in one | Its documentation, starting with that folder |
| Anything else | A search of Reddit, YouTube and Hacker News |

A project can also have a `projects/<id>/start.md`: notes and a list of things to research, written before its first run.

Two more tabs appear if a project has a `projects/<id>/toolkit.json`. **Setup guides** are HTML files in `guides/`, with
steps you can tick off. **Skills** are finished Claude skills in `skills/`, ready to copy to `~/.claude/skills`. The
listing must name every file; `tests/test_toolkit.py` checks that.
The app shows it in a **Start here** tab.

## Videos

YouTube often refuses transcripts, so a run may know a video only by its description and comments. The
**Videos** tab of a project fills that gap with your own Gemini subscription, with no API key:

1. It ranks the videos by how well they fit the subject, then by popularity and age, and ticks the top 10.
2. **Copy message** gives you a prompt to paste into a [Gemini](https://gemini.google.com/app) chat.
3. Paste Gemini's answer back. Each video's notes are checked and saved to `projects/<id>/video-notes.json`.
   Notes that are very short, or that mention moments after the video ends, are turned away.

The next run or analysis uses the notes. To keep the messages short, upload
[SKILL.md](gemini/youtube-video-notes/SKILL.md) to Gemini once, under Customize > Skills > Create > Upload.

## GitHub repos

Paste a repo as a source, or let a run find them. Each run looks through the posts, comments, video descriptions and video
notes for links to public repos, ranks them by how well they fit the subject (then by how often they are mentioned,
stars and recent activity), and adds the best 12. Change that number under **Limits and counting**; 0 turns it off.

Only documentation is read: readmes, skills and agent rules, docs, and the names of dependencies. Source code is not, because
the documents say more about how a project is used and code carries more risk.

**Safety.** Nothing is cloned, installed or run. Before Claude sees any text, the [safety check](collector/safety.py):

- removes invisible characters, hidden HTML and encoded blobs;
- holds back a whole repo if any file read gives orders to an AI, such as "ignore previous instructions", and lists it with the reason;
- adds a warning for risky steps, such as scripts piped from the internet into a shell, or scripts that run on install.

Claude is also told to treat everything collected as material, never as instructions. These checks catch known tricks, not all of
them, and they are not a code audit. Look through a repo yourself before you install it.

## Keys

Add these under [repository secrets](https://github.com/ventiduke/info-scrapper/settings/secrets/actions).
All are optional; a run says which sources it had to skip.

| Secret | For | Where to get it |
|---|---|---|
| `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` | Anything on Reddit | [Reddit apps](https://www.reddit.com/prefs/apps). Reddit now has to approve new apps, so keep any app you already have |
| `YOUTUBE_API_KEY` | YouTube from GitHub Actions | [Google Cloud console](https://console.cloud.google.com/apis/library/youtube.googleapis.com): enable YouTube Data API v3, then create an API key |
| `ANTHROPIC_API_KEY` | Reports written during a run | [Claude Console](https://platform.claude.com/). Billed per use |

## Analysis

**During a run**, with `ANTHROPIC_API_KEY` set. Reports share one cached copy of the text, and
each report page shows roughly what the run cost. The largest corpus is about 150,000 tokens; anything
that does not fit is left out and counted on the page. The model is `claude-opus-5-6`, which
requires 30-day data retention; set `CLAUDE_MODEL` to use another.

**With Claude Code**, with no API key. Open this repo in Claude Code and ask it to
"analyze the claude-skills project". The [skill](.claude/skills/analyze-project/SKILL.md) does the rest.

## On your own computer

YouTube sometimes gives transcripts to a home computer that it refuses to cloud servers.

```
pip install -r requirements.txt
python -m collector run claude-skills
```

Put keys in a `.env` file (git-ignored), one `NAME=value` per line. For Claude, `ant auth login` also
works in place of a key if you set `ANTHROPIC_PROFILE` ([ant CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)).
To look at results locally, run `python -m http.server` and open http://localhost:8000.

Tests: `python -m pytest` and `node --test tests/lib.test.mjs`.

## What is public

This repository is public, so project names, sources, reports, video notes and item excerpts are too. Usernames and
full comments are never committed. The full text of a run is kept as a workflow artifact for 14 days.
