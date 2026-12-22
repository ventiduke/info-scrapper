This guide follows the order you would work in. It assumes one person or a small team directing an AI coding agent.

## 1. Choose a small idea yourself

- Pick **one core mechanic** and describe it in a sentence. Creators repeatedly say AI-supplied ideas come out generic; one year-long project nearly became an ordinary tower defence before its developer replaced the concept [#20](https://www.youtube.com/watch?v=Citu9tlrjRs).
- Keep the scope small. One solo developer cut nine characters and three biomes to three and one to reach a demo [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g).
- Avoid mixing many genres. The same developer later paused his playtest for that reason [#79](https://www.youtube.com/watch?v=lf57tKke_XA).

## 2. Pick an engine

| Choose | When |
|---|---|
| Browser (Three.js) | Tiny, shareable prototypes with no setup [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) |
| Godot | Light 2D games; also praised for web export [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#20](https://www.youtube.com/watch?v=Citu9tlrjRs) |
| Unity | Stylised 3D, weaker hardware, or you want many ready-made assets [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#16](https://www.youtube.com/watch?v=uxMTXmWcF48) |
| Unreal | Realistic 3D [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) |
| Roblox Studio | You want movement, vehicles and animation already built in [#26](https://www.youtube.com/watch?v=40uLICzHbFI) |

Familiarity counts: one creator got faster results in Unity than Unreal because he could explain what he wanted [#2](https://www.youtube.com/watch?v=19bPFaUszM0). Do not have AI write a custom engine for a game you mean to sell; the reported risk is that it works only on your own PC [#23](https://www.youtube.com/watch?v=42nANeYph2I).

Spend a day learning the editor, so that you can check what the agent did [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0).

## 3. Set up the project

1. **Use a project-based agent** such as Claude Code or Codex, not a chat window [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0). One guide suggests $20 a month for small games and $100 for steady work [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0). A commenter on a $20 plan used up a five-hour allowance in an hour or two with Astra 6.3 [#15](https://www.youtube.com/watch?v=AhRVSVxt3rM).
2. **Start Git on day one** and commit each working feature. You can then ask the agent which commit broke something [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo).
3. **Keep a backup outside the project, and leave permission prompts on.** An agent running with prompts skipped deleted a user's application data after mishandling a folder name with a space [#114](https://www.reddit.com/r/ClaudeCode/comments/1xqfp7m/opus_55_xhigh_just_deleted_all_my_apps_data/).
4. **Write a short rules file** (`CLAUDE.md` or `AGENTS.md`). Remove anything that offers two options, because the agent may pick either [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0). One developer's rule to follow the 12 principles of animation noticeably improved timing [#25](https://www.youtube.com/watch?v=HLVSZke7bSw).
5. **Connect the engine:**
   - *Unreal 5.8 or later:* built-in MCP support [#11](https://www.youtube.com/watch?v=UQTy16C48D0).
   - *Roblox Studio:* turn on Assistant, then enable MCP servers in its menu [#26](https://www.youtube.com/watch?v=40uLICzHbFI).
   - *Unity:* creators use the Unity CLI or Unity MCP [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#20](https://www.youtube.com/watch?v=Citu9tlrjRs). For asset skills in Unity AI, open `Edit → Preferences → AI → Skills` and change each from `Deny` to `Allow` [#16](https://www.youtube.com/watch?v=uxMTXmWcF48).
   - *Blender:* an MCP server lets the agent model and check its work. One Rust version offers a read-only mode and undo for every change [#38](https://github.com/EL4CTEO/rust-blender-mcp).

## 4. Build a rough playable version

- Expect the first prompt to give basic shapes and a bare scene. That is normal [#6](https://www.youtube.com/watch?v=WhWutMiW1lI) [#13](https://www.youtube.com/watch?v=HneWznyXsSo).
- **Describe behaviour, not code.** For example: "I want to look at a card, press a button, and have it fly smoothly to my hand" [#4](https://www.youtube.com/watch?v=XX99tMlUcZw).
- With GPT models, ask for a user interface and for real assets, or you may get neither [#14](https://www.youtube.com/watch?v=16DEaqVG92U).
- Say whether levels should be editable scenes or prefabs. Otherwise they may be buried in code [#19](https://www.youtube.com/watch?v=0RXkwFKovgk).
- Do not add paid art tools until the mechanic is fun [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0).

## 5. Add features one at a time

1. Write a short, non-technical spec: what the player sees, does and hears [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g).
2. Ask the agent to **read the existing code and reuse a named pattern**, with no guessing [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo).
3. Ask for a plan and correct the plan, which is cheaper than correcting code [#28](https://www.youtube.com/watch?v=GQGfzIezTn0). Skip this for narrow UI tweaks [#29](https://www.youtube.com/watch?v=8KFv7NjUqDk).
4. Keep the context small. Moving a shop panel into its own prefab stopped the agent reading unrelated managers [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g).
5. Ask whether the engine already does this. Two days were lost on a custom attack system when default navigation settings were enough [#31](https://www.youtube.com/watch?v=DlMpWZk_ZZE).
6. Play it, then report **what you expected and what happened** [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo).
7. After one or two failed fixes, ask for logging or look yourself. Check tags, materials, disabled objects and empty inspector slots first [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo) [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g) [#19](https://www.youtube.com/watch?v=0RXkwFKovgk).
8. Commit, then start the next feature.

Run one agent at a time until testing is no longer what holds you up [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo). Save sub-agents for research, reviewing a plan or clearly separate files [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g) [#47](https://github.com/majidmanzarpour/threejs-game-skills).

## 6. Set a visual target and let the agent check itself

1. Take a screenshot of your game and have an image model redraw it as you want it to look [#13](https://www.youtube.com/watch?v=HneWznyXsSo). The dream-loop skill advises asking for a **real in-engine screenshot**, not "concept art", because the agent will try to match it [#41](https://github.com/achimala/dream-loop).
2. Have the agent build towards it and take its own screenshots.
3. Have a **separate** agent, which sees only the images, list the differences [#41](https://github.com/achimala/dream-loop) [#43](https://www.reddit.com/r/ClaudeAI/comments/1xw376f/i_built_a_swimmable_underwater_world_in_one_97_kb/) [#61](https://www.reddit.com/r/ClaudeAI/comments/1x7v7gj/this_is_61_kb_html_file/).
4. Give it a time or round limit. Open-ended loops can use a lot of tokens [#41](https://github.com/achimala/dream-loop).
5. Set a performance target too. One scene was tuned against a frame-time goal and a timed fly-through [#43](https://www.reddit.com/r/ClaudeAI/comments/1xw376f/i_built_a_swimmable_underwater_world_in_one_97_kb/).

WebGPU gives striking browser scenes but needs suitable hardware [#61](https://www.reddit.com/r/ClaudeAI/comments/1x7v7gj/this_is_61_kb_html_file/). One Three.js skill collection uses it only when a project benefits, with a WebGL fallback [#47](https://github.com/majidmanzarpour/threejs-game-skills).

## 7. Make the art

**3D models**
- Go from **2D image to 3D**, not straight from text [#26](https://www.youtube.com/watch?v=40uLICzHbFI).
- Generate characters in parts and assemble them in Blender [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c) [#11](https://www.youtube.com/watch?v=UQTy16C48D0).
- Approve the model before any rigging or animation, to avoid wasted work [#25](https://www.youtube.com/watch?v=HLVSZke7bSw).
- Budget time for hidden polygons, UVs, texture baking and assembly [#109](https://www.youtube.com/watch?v=c2ZsNhlYftM) [#139](https://www.youtube.com/watch?v=zGi4XE02S4w).
- Tripo is the most often used generator here. A commenter reported missing faces on low-poly buildings and HD models too heavy for games [#89](https://www.youtube.com/watch?v=Wn12lq8QwlM). Another warned that Tripo's agentic canvas charges per single model by default [#139](https://www.youtube.com/watch?v=zGi4XE02S4w). Hunyuan 3D is the usual free choice [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk).

**Animation**
- Start humanoids from Mixamo or ActorCore [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c).
- For unusual creatures, pose key frames by hand or give a reference video. Text alone broke the legs [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c).
- RGB MoCap turns video into animation locally, and one test had it beating two rivals in five of six clips [#73](https://www.youtube.com/watch?v=XF-ouvnWlx8). A commenter says it is not licensed for commercial use, while its own documentation describes a commercial route for one model. Check the terms first [#35](https://github.com/toyxyz/toyxyz_RGBMocap) [#73](https://www.youtube.com/watch?v=XF-ouvnWlx8).

**Sound**
- Agents cannot hear, so review every sound and the overall volume yourself [#26](https://www.youtube.com/watch?v=40uLICzHbFI). Loud or unbalanced audio came up in several finished games [#19](https://www.youtube.com/watch?v=0RXkwFKovgk) [#20](https://www.youtube.com/watch?v=Citu9tlrjRs).

## 8. Use pstack and similar skills carefully

pstack is a set of general coding skills in Cursor's plugin repository [#32](https://github.com/cursor/plugins). It is not made for games, and nothing collected here measures its effect on one. The parts that fit the problems above:

| Skill | Use it for |
|---|---|
| `reframe` | Turning a loose description into the proper terms, such as "coyote time" [#22](https://www.reddit.com/r/aigamedev/comments/1ykz3uz/we_have_spells_now/) [#32](https://github.com/cursor/plugins) |
| `sharpen` | Making a rough prompt deeper, not bigger, before work starts [#22](https://www.reddit.com/r/aigamedev/comments/1ykz3uz/we_have_spells_now/) [#32](https://github.com/cursor/plugins) |
| `architect` | Sketching two structures before a large system is written [#32](https://github.com/cursor/plugins) |
| `create-verification-skill` | Giving the agent a repeatable way to launch the game, drive it and capture proof [#32](https://github.com/cursor/plugins) |
| `correct` | Turning a mistake the agent keeps repeating into a test or check [#32](https://github.com/cursor/plugins) |
| `arena` | Having several models attempt the same hard task, then merging the best parts; expect high token use [#32](https://github.com/cursor/plugins) |

**Before installing:** an automatic check found that this repository runs a script straight from the internet, and it states no licence [#32](https://github.com/cursor/plugins). Nobody has audited it, so look through the files first. A commenter gives `/add-plugin pstack` for Cursor and says there is a Claude Code route too [#22](https://www.reddit.com/r/aigamedev/comments/1ykz3uz/we_have_spells_now/).

For browser games, threejs-game-skills is closer to the subject, with separate skills for gameplay, graphics, UI, debugging and testing [#47](https://github.com/majidmanzarpour/threejs-game-skills). Its claims are its maker's own.

## 9. Playtest early

- Put the game in front of other people before you polish it. Even a little feedback was among the most useful information one developer got [#79](https://www.youtube.com/watch?v=lf57tKke_XA).
- Let someone who has not seen the game try it. An outside tester found unfair hitboxes and unclear scoring at once [#19](https://www.youtube.com/watch?v=0RXkwFKovgk).
- An automated playtester can hunt for bugs; one ran for 15 minutes and wrote a report, in a sponsored video [#13](https://www.youtube.com/watch?v=HneWznyXsSo). It cannot tell you whether the game is fun.
- Ask a model that can watch video to review your trailer as a player of that genre [#15](https://www.youtube.com/watch?v=AhRVSVxt3rM).

## 10. Prepare to release

- Put your Steam page up **before** showing the game publicly, because simple ideas are now copied quickly [#12](https://www.youtube.com/watch?v=yENQRaUr_QI).
- If it takes off, release sooner, even in Early Access [#12](https://www.youtube.com/watch?v=yENQRaUr_QI).
- Do not count on devlogs alone: one developer gained about 600–700 wishlists from more than 18 months of them, and about 3,000 from one YouTuber's coverage [#25](https://www.youtube.com/watch?v=HLVSZke7bSw).

## Mistakes people report

- Expecting a finished game from one prompt [#13](https://www.youtube.com/watch?v=HneWznyXsSo) [#113](https://www.youtube.com/watch?v=_BjMCeHFle0).
- Using the strongest model at maximum effort for every task [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c).
- Letting the agent mark its own work as approved [#25](https://www.youtube.com/watch?v=HLVSZke7bSw).
- Asking leading questions such as "why did you do X?", which one commenter says makes models agree to things that are not true [#142](https://www.reddit.com/r/ClaudeCode/comments/1y9hyt6/claude_is_hiding_evidence_in_my_ml_research/).
- Changing engine version close to a deadline; one team stayed on 5.8 to avoid new bugs in 5.9 [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c).
- Installing tools unread. One commenter claimed that ransomware was found in the HairDeck repository. This is unconfirmed, but reason enough to be careful [#109](https://www.youtube.com/watch?v=c2ZsNhlYftM).
