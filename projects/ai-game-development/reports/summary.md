## What matters most

1. **Iteration beats the clever first prompt.** Creators who shipped or got close describe dozens to hundreds of small play-and-correct rounds. One Unity developer released a Steam game after 200–300 prompts over about two weeks of game work [#4](https://www.youtube.com/watch?v=XX99tMlUcZw) [#6](https://www.youtube.com/watch?v=WhWutMiW1lI). A test of two leading models on the same detailed brief ended with neither producing a polished game in one shot [#113](https://www.youtube.com/watch?v=_BjMCeHFle0).
2. **The bottleneck has moved from writing code to testing and taste.** One solo developer, ten months in, says 95% of his time goes on checking what Claude Code built [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo). He later paused his public playtest because the game looked good in videos but was not fun to play [#79](https://www.youtube.com/watch?v=lf57tKke_XA).
3. **Claude Code is the most common coding agent in the collected game projects, with GPT Astra in Codex as the main rival.** Several creators use both: one for long game logic, the other for visuals or as a critic [#2](https://www.youtube.com/watch?v=19bPFaUszM0) [#20](https://www.youtube.com/watch?v=Citu9tlrjRs) [#85](https://www.youtube.com/watch?v=lsSZnc4SFS8).
4. **Connecting the agent to the engine and to Blender matters as much as the model.** The agent can then place objects, wire scenes and look at the result [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c) [#26](https://www.youtube.com/watch?v=40uLICzHbFI) [#38](https://github.com/EL4CTEO/rust-blender-mcp).
5. **AI 3D assets are usable, but rarely finished.** Reports of hidden polygons, broken UVs, missing faces and manual assembly fixes keep appearing [#89](https://www.youtube.com/watch?v=Wn12lq8QwlM) [#109](https://www.youtube.com/watch?v=c2ZsNhlYftM) [#139](https://www.youtube.com/watch?v=zGi4XE02S4w).
6. **Ideas should stay human.** Creators in several separate videos say games designed by AI come out generic [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk) [#20](https://www.youtube.com/watch?v=Citu9tlrjRs).

## Main themes

### Building in small, checked steps
The common pattern is one core mechanic first, then visuals. One guide aims for a playable prototype within an hour, before any asset tools are connected [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0). A developer who spent a year on a tower-defence game also prototyped the mechanics before adding visuals [#20](https://www.youtube.com/watch?v=Citu9tlrjRs).

Prompts work best when they describe what the player should see and feel, not the code [#4](https://www.youtube.com/watch?v=XX99tMlUcZw) [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo). Vague requests such as "make it better" produce generic results, while specific notes on foot sliding, bullet travel or grip poses move the game forward [#13](https://www.youtube.com/watch?v=HneWznyXsSo).

### Giving the agent eyes
Several independent projects have the agent look at its own output:

- An underwater scene was checked by a separate agent that saw only the renders, plus a timed fly-through [#43](https://www.reddit.com/r/ClaudeAI/comments/1xw376f/i_built_a_swimmable_underwater_world_in_one_97_kb/). The same author used the approach for an ocean scene [#61](https://www.reddit.com/r/ClaudeAI/comments/1x7v7gj/this_is_61_kb_html_file/).
- The dream-loop skill has a critic compare live screenshots with a target image until they match [#41](https://github.com/achimala/dream-loop).
- The threejs-game-skills collection uses screenshots, canvas checks and automated playtests [#47](https://github.com/majidmanzarpour/threejs-game-skills).
- One Unity developer reviews animations as recorded clips on a local web page instead of opening the engine each time [#25](https://www.youtube.com/watch?v=HLVSZke7bSw).

Sound is the gap: agents cannot hear their output, so audio needs a person [#26](https://www.youtube.com/watch?v=40uLICzHbFI).

### Context and structure
Isolating a UI panel in its own prefab stopped the agent reading unrelated files [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g). Telling it to read existing code and copy an established pattern gave better first results [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo). Unusual, non-standard designs were much buggier than common ones [#24](https://www.youtube.com/watch?v=l28RMLM5Oks). Leaving "either/or" notes in project documents made the agent pick at random [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0).

### Cost
Reported spending varies enormously:

| Project | Reported cost |
|---|---|
| Two simple games with Gemini 4 Neon and free 3D tools | about $6 and $15 [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk) |
| Similar games with Claude Fable 5.2 and paid assets | about $154 and $200 [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk) |
| Roblox parody game, 3 days | $642 [#26](https://www.youtube.com/watch?v=40uLICzHbFI) |
| Cosy farming game, 6 weeks | $600 [#20](https://www.youtube.com/watch?v=Citu9tlrjRs) |
| Tower-defence game, 1 year | $400 a month [#20](https://www.youtube.com/watch?v=Citu9tlrjRs) |
| Week-long MMO prototype | $6,528 at API prices; about $1,000 in subscriptions [#2](https://www.youtube.com/watch?v=19bPFaUszM0) |

## Where people disagree

- **Which model is best.** One creator says Fable 5.2 clearly beat Gemini 4 Neon on polish [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk), but that GPT-6.3 Astra is about four times cheaper per task and stronger on visuals [#85](https://www.youtube.com/watch?v=lsSZnc4SFS8). Another moved to Astra 6.3 as his main model [#15](https://www.youtube.com/watch?v=AhRVSVxt3rM). In both cases these are the creators' own tests.
- **Design document or not.** One guide warns that a big design document stalls beginners [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0). Commenters on that video and another report good results from starting with a detailed one [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#113](https://www.youtube.com/watch?v=_BjMCeHFle0). A middle route is a short, non-technical spec per feature [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g).
- **Many agents or one.** Running 5–10 sub-agents at once is praised for speed [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk). A solo developer found parallel sessions overwhelming because he could not test fast enough [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo), and one skill collection normally allows at most two workers [#47](https://github.com/majidmanzarpour/threejs-game-skills).
- **Whether skills still matter.** One creator says they matter far less with newer models [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0). Another says skills bundled with Unity assets save tokens and stop the agent rebuilding what you already own [#16](https://www.youtube.com/watch?v=uxMTXmWcF48); that video was sponsored by Unity.
- **Whether AI should be used at all.** One long-time developer says it took the joy out of the work and is inconsistent [#4](https://www.youtube.com/watch?v=XX99tMlUcZw), and comments on AI-made games are often hostile [#19](https://www.youtube.com/watch?v=0RXkwFKovgk).

## Common problems and reported fixes

| Problem | Fix people report |
|---|---|
| Agent stuck on a bug for an hour or more | Check simple engine settings yourself; one case was a missing tag [#19](https://www.youtube.com/watch?v=0RXkwFKovgk). After one or two failed tries, add logging [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo) |
| Missing or hidden references in Unity | Inspect the prefab by hand after the agent wires it [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo) [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g) |
| No interface, or crude shapes instead of models | With GPT models, ask for UI and real assets explicitly [#14](https://www.youtube.com/watch?v=16DEaqVG92U) |
| Broken poses on unusual creatures | Pose key frames by hand, or supply a reference video [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c) |
| Over-built systems | Ask whether a built-in engine feature is enough [#28](https://www.youtube.com/watch?v=GQGfzIezTn0) [#31](https://www.youtube.com/watch?v=DlMpWZk_ZZE) |
| Lost files | Keep Git and backups, and do not skip permission prompts. One unattended agent wiped months of data through a path with a space in it; most was later recovered [#114](https://www.reddit.com/r/ClaudeCode/comments/1xqfp7m/opus_55_xhigh_just_deleted_all_my_apps_data/) |

## What is changing

- Engines are adding agent support directly: Unreal Engine 5.8 has a native MCP connection and 5.9 adds an in-editor assistant [#11](https://www.youtube.com/watch?v=UQTy16C48D0); Roblox Studio has its own MCP switch [#26](https://www.youtube.com/watch?v=40uLICzHbFI); Unity assets can ship with skills [#16](https://www.youtube.com/watch?v=uxMTXmWcF48).
- Copying is faster. Developers advise putting up a Steam page before showing a game publicly [#12](https://www.youtube.com/watch?v=yENQRaUr_QI).
- Coding tutorials are losing their audience: one large Unity channel reports drops of 35–50% on its courses [#6](https://www.youtube.com/watch?v=WhWutMiW1lI).
- Advice ages quickly. The same developer cancelled Claude in one early video [#30](https://www.youtube.com/watch?v=PBbKpwAYTnY) and built his whole game with it later [#24](https://www.youtube.com/watch?v=l28RMLM5Oks).

## How far to trust this

- **No transcripts were available for any video.** Thirty have notes written by another AI, marked as partly watched. The others are known only from their description and top comments.
- **One channel supplies much of the 3D and model-comparison evidence**, and its videos nearly all carry affiliate or sponsor links for Higgsfield, Tripo or Aura. Treat its rankings as one interested voice, not many.
- **Only part of the collection was read in detail:** 152 of 395 items. Your own links and the videos with notes came first, then the most popular items from each source, and many were shortened.
- Costs, speeds and token counts are the creators' own figures.
- Many videos show no date, so some advice may be more than a year old.
- Unity and Unreal are well covered. Godot, 2D work, audio, multiplayer and mobile are thin. Few of the AI-made games have a sales record.
