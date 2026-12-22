**What matters most**

- **The `description` line decides whether a skill gets used.** Claude first sees only each skill's name and short description, and opens the full steps when a job seems to match [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). A vague description means the skill never runs, however good its steps are.
- **Not triggering is the failure with the most evidence behind it.** One scan of 215 public skills judged that 69% have a description that won't reliably trigger [#19](https://news.ycombinator.com/item?id=49744398). Another, of more than 4,000 popular skills, found over 1,000 that never say when to use them [#3](https://news.ycombinator.com/item?id=50889337). Both scans were published by people promoting their own checking tool.
- **Get the job right in an ordinary chat first, then save it as a skill.** Tutorials recommend this, or having a skill-making skill interview you, rather than starting from a blank file [#10](https://www.youtube.com/watch?v=wO8EboopboU) [#18](https://www.youtube.com/watch?v=kS1MJFZWMq4) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4).
- **Test, correct, test again.** Re-running the same request after changing one rule is the step viewers of one tutorial praised most [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4).
- **Treat other people's skills as untrusted.** The larger scan found over 100 that download something and run it straight away [#3](https://news.ycombinator.com/item?id=50889337), and two tutorials tell viewers to be careful what they install [#14](https://www.youtube.com/watch?v=O6tQ6V_P8a0) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4).
- **Most of this corpus is selling something.** Read it for the methods, not for claims about results.

## Main themes

### What a skill is
The sources agree on the basics. A skill is a folder with one main file, `SKILL.md`, that holds a name, a description and the steps for one job [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw) [#12](https://www.youtube.com/watch?v=fOxC44g8vig) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). It can also carry reference files or scripts [#8](https://www.youtube.com/watch?v=zKBPwDpBfhs) [#18](https://www.youtube.com/watch?v=kS1MJFZWMq4). Rules that always apply belong in `CLAUDE.md` or `AGENTS.md`, and the steps for one job belong in a skill [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw). One commenter's example: "never invent a price" is a general rule, while turning a call transcript into tasks is a skill [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw).

### What people build
- **Business admin:** customer-care replies [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4), catering quotes [#14](https://www.youtube.com/watch?v=O6tQ6V_P8a0), replies to long email threads [#22](https://www.youtube.com/watch?v=O_z9vDLgvoY), receipts and expenses [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).
- **Writing and marketing:** brand voice, repurposed content, SEO audits and reports [#16](https://www.youtube.com/watch?v=-DawhgUKiOg) [#26](https://www.youtube.com/watch?v=hclMTAG-PMw), and a condensed email marketing reference [#9](https://news.ycombinator.com/item?id=47096335).
- **Software work:** code review from five angles [#11](https://news.ycombinator.com/item?id=46934203), finding and fixing bugs [#13](https://news.ycombinator.com/item?id=47399731), planning with visual options [#15](https://news.ycombinator.com/item?id=47268018), setting up a web project [#21](https://news.ycombinator.com/item?id=47114337).

Commenters respond best to a narrow, low-risk job with a visible result, such as email replies saved as drafts [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4) or a weekly receipt sweep [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).

### Checks and limits inside a skill
The more thoughtful examples restrict what Claude may do. One pair of debugging skills makes diagnosis read-only, caps the number of attempts and makes changes on a temporary branch [#13](https://news.ycombinator.com/item?id=47399731). Business examples keep emails as drafts for a person to approve [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4) [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).

## Where people disagree

- **Is triggering automatic?** Anthropic's videos say Claude applies skills whenever they are relevant [#2](https://www.youtube.com/watch?v=bjdBVZa66oU) [#12](https://www.youtube.com/watch?v=fOxC44g8vig). A commenter says skills are not used consistently and have to be named explicitly [#2](https://www.youtube.com/watch?v=bjdBVZa66oU). The scans support the doubt, but blame badly written descriptions [#3](https://news.ycombinator.com/item?id=50889337) [#19](https://news.ycombinator.com/item?id=49744398). Nothing here measures how often a *well-written* skill triggers.
- **One skill or many?** One course builds chains of skills run by a "manager" skill [#16](https://www.youtube.com/watch?v=-DawhgUKiOg). A viewer asked whether that fills the context window and got no reply in the collected comments [#16](https://www.youtube.com/watch?v=-DawhgUKiOg). Other advice is to finish one skill before starting the next [#26](https://www.youtube.com/watch?v=hclMTAG-PMw).
- **Is it new at all?** A few commenters see skills as saved text files presented as an innovation [#2](https://www.youtube.com/watch?v=bjdBVZa66oU) [#18](https://www.youtube.com/watch?v=kS1MJFZWMq4). Many more say that saving instructions once is exactly the benefit [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4).
- **Should Claude write your email?** Drafting replies is the most common example, but one commenter objects that it mutes your own voice [#20](https://www.youtube.com/watch?v=H0vIPXtrlHw).

## Common problems and reported fixes

| Problem | Reported fix or status |
|---|---|
| The skill never fires | Rewrite the description with the words you would really type, then test several phrasings [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4) |
| Skills or the Customize menu are missing | Turn on code execution [#14](https://www.youtube.com/watch?v=O6tQ6V_P8a0) or "Create and edit files" [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4); on a work plan an admin may control it [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4). Some viewers still could not find the menu [#22](https://www.youtube.com/watch?v=O_z9vDLgvoY) [#28](https://www.youtube.com/watch?v=UFaeHfQkoQ4) |
| Files are saved to a sandbox instead of the computer | Reported by one commenter, with no fix given [#10](https://www.youtube.com/watch?v=wO8EboopboU) |
| Source material is too big for the context window | Put a condensed version in the skill. The two copies can then drift apart [#9](https://news.ycombinator.com/item?id=47096335) |
| A skill made in one chat can't be updated from another | One commenter's report, with no fix given [#20](https://www.youtube.com/watch?v=H0vIPXtrlHw) |
| Usage limits run out | A frequent complaint, mostly on the Pro plan [#8](https://www.youtube.com/watch?v=zKBPwDpBfhs) [#10](https://www.youtube.com/watch?v=wO8EboopboU) [#18](https://www.youtube.com/watch?v=kS1MJFZWMq4). The corpus does not show whether skills help or hurt |

## What is changing

- **Skills are spreading beyond Claude.** Items describe the same `SKILL.md` format working in other coding agents such as Codex and Cursor [#3](https://news.ycombinator.com/item?id=50889337) [#7](https://news.ycombinator.com/item?id=47613527) [#27](https://www.youtube.com/watch?v=x7aJF1wIlQk).
- **Checking tools have appeared.** Two linters for skills were announced in the last four months covered [#3](https://news.ycombinator.com/item?id=50889337) [#19](https://news.ycombinator.com/item?id=49744398).
- **Instructions date quickly.** A viewer called a November 2025 tutorial outdated after five months, and its channel has since published a newer version [#10](https://www.youtube.com/watch?v=wO8EboopboU) [#22](https://www.youtube.com/watch?v=O_z9vDLgvoY). One commenter says official documentation now warns against long skills [#16](https://www.youtube.com/watch?v=-DawhgUKiOg); the corpus doesn't include that page, so check it.

## How far to trust this

- **The videos were not actually read.** No transcripts were collected (YouTube refused them), so all 16 videos are known only by their description, chapter titles and comments. Several advertise a "six-step framework" or "six rules" whose content is not here [#8](https://www.youtube.com/watch?v=zKBPwDpBfhs) [#16](https://www.youtube.com/watch?v=-DawhgUKiOg).
- **Nearly everything is promotional.** Three videos are Anthropic's own [#2](https://www.youtube.com/watch?v=bjdBVZa66oU) [#12](https://www.youtube.com/watch?v=fOxC44g8vig) [#18](https://www.youtube.com/watch?v=kS1MJFZWMq4). Each of the other 13 promotes a sponsor, course, paid community, affiliate link or its maker's product. Ten of the 12 Hacker News items are "Show HN" posts by the maker, and most have no comments, so their claims are untested.
- **Some comments look planted.** Similar plugs for the same services appear under unrelated videos [#1](https://www.youtube.com/watch?v=mKqDoEfcEC4) [#26](https://www.youtube.com/watch?v=hclMTAG-PMw), [#4](https://www.youtube.com/watch?v=OUbEeJOxjyw) [#6](https://www.youtube.com/watch?v=hCL0sWxWJKw), [#10](https://www.youtube.com/watch?v=wO8EboopboU) [#20](https://www.youtube.com/watch?v=H0vIPXtrlHw). One Hacker News post has mostly gibberish replies [#7](https://news.ycombinator.com/item?id=47613527).
- **What is missing:** Reddit, Anthropic's written documentation, long-term users, and any before-and-after measurement of a skill's value.
