## What tools are best?

**For most people: Claude Code or Codex as the agent, connected to Unity, Unreal or a Three.js project, with Blender for clean-up, Tripo or Hunyuan 3D for models, and Git from the first day.** No single model wins everywhere, and most comparisons come from creators with sponsors or affiliate links.

| Job | Best supported choice | Budget choice | Watch out for |
|---|---|---|---|
| Coding and game logic | Claude Code with Fable 5.2 for hard work and Opus 5.5 for the rest [#2](https://www.youtube.com/watch?v=19bPFaUszM0) [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c) | Gemini 4 Neon [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk), or OpenCode with DeepSeek [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) | Usage limits and cost |
| Visuals and layout | GPT-6.3 Astra [#15](https://www.youtube.com/watch?v=AhRVSVxt3rM) [#85](https://www.youtube.com/watch?v=lsSZnc4SFS8) | Gemini 4 Neon [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk) | Astra may skip the interface and real assets unless asked [#14](https://www.youtube.com/watch?v=16DEaqVG92U) |
| Engine | Unity for stylised 3D, Unreal for realism [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) | Godot, or Three.js in the browser [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) | Use what you know; familiarity gave one creator faster results [#2](https://www.youtube.com/watch?v=19bPFaUszM0) |
| 3D models | Tripo [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c) | Hunyuan 3D [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk) | Expect clean-up in Blender [#139](https://www.youtube.com/watch?v=zGi4XE02S4w) |
| Animation | Mixamo as a base, polished in Blender [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c) | RGB MoCap, run locally [#73](https://www.youtube.com/watch?v=XF-ouvnWlx8) | Check its terms for commercial use [#35](https://github.com/toyxyz/toyxyz_RGBMocap) [#73](https://www.youtube.com/watch?v=XF-ouvnWlx8) |
| Browser games | threejs-game-skills [#47](https://github.com/majidmanzarpour/threejs-game-skills) | dream-loop for visuals only [#41](https://github.com/achimala/dream-loop) | Claims are the makers' own |
| Better prompts | pstack's `reframe` and `sharpen` [#22](https://www.reddit.com/r/aigamedev/comments/1ykz3uz/we_have_spells_now/) [#32](https://github.com/cursor/plugins) | Write what the player should see and feel [#4](https://www.youtube.com/watch?v=XX99tMlUcZw) | It runs a script straight from the internet; read it before installing [#32](https://github.com/cursor/plugins) |

**Is the expensive option worth it?** It depends on the goal. In one side-by-side test, Fable 5.2 with paid assets won all three games on polish, but cost about 26 and 13 times as much as Neon with free tools on the two games with totals given [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk). Use the cheap set to find out whether an idea is fun. The test was sponsored by the asset service on the expensive side.

Tools built for game engines, such as Aura and Bezi, may save setup time. The evidence for them is almost entirely sponsored or affiliate content [#13](https://www.youtube.com/watch?v=HneWznyXsSo) [#14](https://www.youtube.com/watch?v=16DEaqVG92U) [#19](https://www.youtube.com/watch?v=0RXkwFKovgk).

## What workflows are best?

**Short rounds: build one small thing, play it, say exactly what is wrong, repeat.** This is the best supported finding in the collection. It comes from separate creators, including one who shipped a Steam game this way [#4](https://www.youtube.com/watch?v=XX99tMlUcZw) [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo) [#13](https://www.youtube.com/watch?v=HneWznyXsSo).

The version with the most support:

1. **Choose the idea yourself** and prototype one mechanic before adding art [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0) [#20](https://www.youtube.com/watch?v=Citu9tlrjRs).
2. **Write a short spec per feature** in player terms, not code [#4](https://www.youtube.com/watch?v=XX99tMlUcZw) [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g).
3. **Have the agent read the project and reuse what is there** [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo) [#16](https://www.youtube.com/watch?v=uxMTXmWcF48).
4. **Correct the plan before the code** on larger features [#8](https://www.youtube.com/watch?v=GxZLC00yJ5g) [#28](https://www.youtube.com/watch?v=GQGfzIezTn0).
5. **Let a separate agent judge screenshots** against a target image [#41](https://github.com/achimala/dream-loop) [#43](https://www.reddit.com/r/ClaudeAI/comments/1xw376f/i_built_a_swimmable_underwater_world_in_one_97_kb/).
6. **Test by hand**, then commit each working step to Git [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo).
7. **Get outside players early.** Good-looking footage hid the fact that one game was not fun [#79](https://www.youtube.com/watch?v=lf57tKke_XA).

**Which variation suits you?**

- *Working alone:* use one agent at a time, since testing is the slow part [#7](https://www.youtube.com/watch?v=xZaSPw14Cfo).
- *Small team:* one three-person team kept agents in step with a sync every 5–10 minutes and shared rules, and shipped a game-jam entry in 93 hours [#10](https://www.youtube.com/watch?v=NKSPxaMpQ4c).
- *Mostly visual work:* use the screenshot-and-critic loop with a time limit [#41](https://github.com/achimala/dream-loop).
- *Never coded before:* start in the browser or a simple engine and learn the editor for a day [#5](https://www.youtube.com/watch?v=DdIe9pIyoy0). One non-programmer built a playable browser game in Godot in four weeks [#20](https://www.youtube.com/watch?v=Citu9tlrjRs).

**What does not work:** expecting a finished game from one prompt [#113](https://www.youtube.com/watch?v=_BjMCeHFle0), letting AI choose the concept [#9](https://www.youtube.com/watch?v=VI8JvxE0hfk) [#20](https://www.youtube.com/watch?v=Citu9tlrjRs), and leaving an agent unattended with permission checks off [#114](https://www.reddit.com/r/ClaudeCode/comments/1xqfp7m/opus_55_xhigh_just_deleted_all_my_apps_data/).

**How sure is this?** The value of iteration and human testing is well supported. The model rankings are not: they change within months and rest largely on one channel. No video had a transcript, so details come from AI-written notes on 30 videos and from descriptions and comments for the rest.
