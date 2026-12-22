This guide takes you from choosing a job to sharing a finished skill. It relies on tutorials' descriptions and chapter lists, viewer comments and posts by tool makers, because the video transcripts were not available. Steps backed by only one source say so.

## 1. Choose a job worth saving

Pick one job that you repeat, that costs you real time, and where a mistake is cheap and easy to spot. One tutorial's advice is to start with the job that costs you the most hours or money, get it running properly, then build the next [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).

Good first candidates from the corpus:

- Draft replies to customer emails, with a few firm rules [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4)
- Turn a messy request into a branded quote [#14](https://www.youtube.com/watch?v=O6tQ6V_P8a0)
- Sort receipts, with unclear ones listed for you to check [#26](https://www.youtube.com/watch?v=hclMTAG-PMw)
- Rewrite text in your own voice, using real samples of your writing [#14](https://www.youtube.com/watch?v=O6tQ6V_P8a0)

**Check that it should be a skill.** A rule for everything you do in a project belongs in `CLAUDE.md` or `AGENTS.md`. The steps for one job belong in a skill [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw).

## 2. Turn skills on

- **Claude app:** skills need file creation or code execution enabled in Settings. The label differs between sources: "Code Execution" [#14](https://www.youtube.com/watch?v=O6tQ6V_P8a0) or "Create and edit files" [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). On a work plan, an admin may control it [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4).
- **Claude Code:** a skill is a folder on disk. Use `~/.claude/skills/<name>/SKILL.md` for a personal skill [#13](https://news.ycombinator.com/item?id=47399731) and `.claude/skills/` inside a repository for a project skill [#11](https://news.ycombinator.com/item?id=46934203) [#22](https://www.youtube.com/watch?v=O_z9vDLgvoY).

Menus change often. If yours doesn't match a tutorial, check the tutorial's date before assuming that something is broken.

## 3. Get it right in a normal chat

Do the job once with Claude, correcting it until you would use the result. Then ask Claude to turn that chat into a skill [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). The alternative is Anthropic's skill-creator, which asks you questions and builds the files for you [#10](https://www.youtube.com/watch?v=wO8EboopboU) [#18](https://www.youtube.com/watch?v=kS1MJFZWMq4).

Gather these while you work:

- **Rules you can check.** One demonstration uses "keep replies under 100 words" and "don't promise a refund" [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4).
- **A finished example,** so that you and Claude can both compare the result with something [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw).
- **Real samples** if style matters. One commenter points to 15 to 20 real emails for a brand-voice skill [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).

## 4. Write the description with the most care

Claude reads only the name and description when deciding whether to open a skill [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). A weak one is the failure with the most evidence behind it [#3](https://news.ycombinator.com/item?id=50889337) [#19](https://news.ycombinator.com/item?id=49744398).

Say what the skill does **and** when to use it, in the words you would actually type [#19](https://news.ycombinator.com/item?id=49744398) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). For example (written for this guide):

| Weak | Better |
|---|---|
| Helps with customer emails. | Drafts replies to customer complaints and order questions. Use when the user pastes a customer email or asks for help answering a customer. |

## 5. Keep the main file focused

- Put steps and rules in `SKILL.md`, and longer background in separate reference files [#8](https://www.youtube.com/watch?v=zKBPwDpBfhs).
- If you have a large body of knowledge, condense it. The maker of a 55,000-word guide found it too big for the context window, and put only the key frameworks and thresholds in the skill [#9](https://news.ycombinator.com/item?id=47096335).
- If you keep a full version as well, plan how to update both. That maker calls drift between the two an unsolved problem [#9](https://news.ycombinator.com/item?id=47096335).
- Check that every file you link to exists. Broken links are one of the faults linters look for [#19](https://news.ycombinator.com/item?id=49744398).

## 6. Set limits

The more a skill can do on its own, the tighter its limits should be.

- **Messages:** save drafts and let a person send them [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4) [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).
- **Uncertain cases:** put them on a short list to check instead of guessing [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).
- **Code changes:** separate read-only diagnosis from fixing, cap the number of attempts, and work on a temporary branch [#13](https://news.ycombinator.com/item?id=47399731).
- **Subagents:** list the tools each one may use. According to one scan, a subagent with no list inherits everything its caller can use, including the command line [#19](https://news.ycombinator.com/item?id=49744398).

## 7. Test two things separately

1. **Does it fire?** Ask for the job in several different ways without naming the skill [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). If it doesn't start, change the description, not the steps.
2. **Is the result right?** Save a few test requests and judge the output before you rely on it [#22](https://www.youtube.com/watch?v=O_z9vDLgvoY). Change one rule, run the *same* request again, and compare [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4).

If it still doesn't start by itself, call it by name. In Claude Code, skills also work as slash commands [#13](https://news.ycombinator.com/item?id=47399731) [#27](https://www.youtube.com/watch?v=x7aJF1wIlQk).

Linters can catch missing "use when" wording and broken links [#3](https://news.ycombinator.com/item?id=50889337) [#19](https://news.ycombinator.com/item?id=49744398). Both of those found here come from people promoting them, and running one means running someone else's code, so review it first.

## 8. Improve it as you use it

When you correct a result, add the correction to the skill so that it sticks [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). One commenter reports that a skill started in one chat could not be updated from another [#20](https://www.youtube.com/watch?v=H0vIPXtrlHw), so keep your own copy of the files.

## 9. Share it, or link several together

You can share a skill as a zip file, through an organisation's shared skills, or from a synced folder [#22](https://www.youtube.com/watch?v=O_z9vDLgvoY). Several skills and connections can be bundled as a plugin [#16](https://www.youtube.com/watch?v=-DawhgUKiOg) [#24](https://www.youtube.com/watch?v=UPMsFibI6qA).

Linking skills into a chain is possible [#16](https://www.youtube.com/watch?v=-DawhgUKiOg), but build and trust each one first. Nobody in this corpus shows how well long chains hold up.

## 10. Before you install someone else's skill

- Read all of it first, including any scripts. Install only from people you trust [#14](https://www.youtube.com/watch?v=O6tQ6V_P8a0) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4).
- Reject anything that downloads and runs code without explaining it. One scan found this in more than 100 popular skills [#3](https://news.ycombinator.com/item?id=50889337).
- Be wary of "tell your agent to fetch this page and follow it". Some makers in this corpus offer exactly that as the quick start [#21](https://news.ycombinator.com/item?id=47114337) [#23](https://news.ycombinator.com/item?id=50247043). It gives a stranger's text control of your computer.

## Mistakes to avoid

- Describing what the skill *is* and never saying when to use it [#3](https://news.ycombinator.com/item?id=50889337) [#19](https://news.ycombinator.com/item?id=49744398)
- Building ten skills at once instead of finishing one [#26](https://www.youtube.com/watch?v=hclMTAG-PMw)
- Letting it send messages before you have reviewed a sample of drafts [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4)
- Making a visual or multi-step skill for a small job. One maker admits theirs is slower, uses more tokens and is overkill for small projects [#15](https://news.ycombinator.com/item?id=47268018)
- Following an old tutorial click by click [#10](https://www.youtube.com/watch?v=wO8EboopboU)
- Paying for a "skills pack" before trying Anthropic's own skill-creator [#18](https://www.youtube.com/watch?v=kS1MJFZWMq4). Many of these tutorials exist to sell one.
