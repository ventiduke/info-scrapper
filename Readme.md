# Info Scrapper

Pick a subject, point it at some sources, and get back a summary, a practical guide, a draft
Claude skill, and counts of what people mention most.

**Open the app:** https://ventiduke.github.io/info-scrapper/

It reads Reddit, YouTube (descriptions, comments and transcripts), Hacker News and any web page.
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
| Anything else | A search of Reddit, YouTube and Hacker News |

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

This is the best way to get YouTube transcripts, which YouTube often refuses to cloud servers.

```
pip install -r requirements.txt
python -m collector run claude-skills
```

Put keys in a `.env` file (git-ignored), one `NAME=value` per line. For Claude, `ant auth login` also
works in place of a key if you set `ANTHROPIC_PROFILE` ([ant CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)).
To look at results locally, run `python -m http.server` and open http://localhost:8000.

Tests: `python -m pytest` and `node --test tests/lib.test.mjs`.

## What is public

This repository is public, so project names, sources, reports and item excerpts are too. Usernames and
full comments are never committed. The full text of a run is kept as a workflow artifact for 14 days.
