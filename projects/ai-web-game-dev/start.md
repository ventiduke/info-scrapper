This is the starting point for learning to build browser games with an AI agent. It covers the tools to use, a first version of the pipeline, and what still needs research. It comes from the 395 items already collected for the [AI Game Development](https://ventiduke.github.io/info-scrapper/#/p/ai-game-development) project, plus a check of the tools' own pages on 22 December 2026. The five skills planned at the end now exist: see **Skills** and **Setup guides** on this page. Where this page and those differ, trust those, because they are newer and were tested.

## Which tools to use

| Job | Start with | Why | Alternative |
|---|---|---|---|
| 3D or 2.5D game | **Three.js**, TypeScript, Vite | 28 collected items mention it, including Voltane, the biggest browser game among them | None came up: Babylon.js and PlayCanvas have no mentions |
| 2D game | **Phaser 4** | Its makers publish [their own skills for Claude Code](https://github.com/phaserjs/skills) | KAPLAY, which has the most tutorials in the collection |
| Physics | **Rapier** | Used by [Voltane](https://www.reddit.com/r/ClaudeGameDev/comments/1y8vacp/voltane_a_full_rc_racing_game_i_built_with_opus/) and the default in [threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills) | Simple hand-written collision for arcade games |
| 3D models | **Code or Blender first**, then Tripo for characters and hero objects | See "Tripo and Blender" below | Hunyuan 3D, Meshy |
| Pictures and concept art | **GPT Image** or **Nano Banana** | The two image tools named most, 8 items each | |
| Pixel art | **PixelLab** to test first | Built for sprites, connects to Claude Code | Sprites drawn by code |
| Effects | **Code**, using [pixelfx](https://github.com/patch-gg/pixelfx) as reference | 244 open-source pixel effects and a Claude Code skill | |
| Human animation | **Mixamo** | Free | ActorCore, video motion capture |
| Sound | **ElevenLabs** for effects, **Suno** for music | Used by Voltane | Recorded libraries. One developer found ElevenLabs effects [hard to steer](https://www.reddit.com/r/aigamedev/comments/1ygyo3u/over_the_edge_i_think_ive_reached_the_most/) and bought engine sounds instead |

### Three.js or something else?

Three.js is the right first choice for 3D. It only draws, though. Physics, input, sound and game rules have to be added, which is why a ready-made scaffold or skill pack helps.

For a purely 2D game, a 2D framework already includes sprites, tilemaps and collision. The collection has little on Phaser (7 mentions) and nothing on using its new skills, so that choice rests on the official skills and is one to test.

Use the ordinary WebGL renderer at first. Voltane and several demos use the newer WebGPU renderer, but Three.js's own notes for AI agents recommend WebGL by default.

### Tripo and Blender

They do different jobs, so one does not replace the other:

- **Tripo** turns a picture or a description into a 3D model. It can also add a skeleton and simplify the mesh.
- **Blender** is where models are cleaned up, put together, given baked textures and exported. Claude can drive it.

You may not need Tripo for the first prototype. Several of the best-looking web demos have no imported models: the [steam train](https://www.reddit.com/r/TopologyAI/comments/1y97aoz/claude_sonnet_built_an_endless_steam_train_ride/) and the [robot octopus](https://www.reddit.com/r/TopologyAI/comments/1xngb4e/this_robot_octopus_is_2616_lines_of_threejs_built/) were built in code. The maker of [Over the Edge](https://www.reddit.com/r/aigamedev/comments/1ygyo3u/over_the_edge_i_think_ive_reached_the_most/) tried Meshy, found the models more realistic, and went back to code-built cars because they suited the game better. Generated models matter most for characters, creatures and detailed objects.

[Tripo's price page](https://www.tripo3d.ai/product-doc/getting-started/pricing-credits) on 22 December 2026:

| | Free | Starter, $5 a month |
|---|---|---|
| Credits a month | 200 | 750 |
| Standard models at 15 credits each | about 13 | 50 |
| Low-poly Smart Mesh P2.0 | 2 trials | listed as unlimited, 100 credits each |
| Export | older H2.5 model only | all versions |
| Who owns the result | **Tripo**; commercial use needs attribution | **You, if the model is set to private** |

So the free plan is fine for learning, but not for a game you want to own. Hunyuan 3D is the free alternative people mention. Its licence still has to be checked.

### 2D tools that came up

- **GPT Image and Nano Banana** make concept sheets, backgrounds and single sprites. Keeping a character the same across animation frames is the hard part.
- **PixelLab** came up only twice, once each way: one person has [Claude drive it and likes the result](https://www.reddit.com/r/ClaudeGameDev/comments/1y9ashi/how_to_make_good_pixel_art_effects_with_claude/), another says tools like it [always turn into a fight](https://www.reddit.com/r/ClaudeGameDev/comments/1yc0scb/free_realtime_tactics_game_with_claude_code_120k/).
- **Art made by code:** one tactics game builds vehicles from simple shapes in Python and [renders them from 32 angles into sprite sheets](https://www.reddit.com/r/ClaudeGameDev/comments/1yc0scb/free_realtime_tactics_game_with_claude_code_120k/). That keeps every angle consistent.
- **Tracing video:** one developer makes green-screen clips with Seedance and has Claude [trace the character frame by frame](https://www.reddit.com/r/ClaudeGameDev/comments/1xpi5m0/experimenting_with_creating_a_pixel_game_with/). They say the video clips were using up their budget.
- **Sprite Fusion's normal map tool** adds [lighting to pixel art](https://github.com/Hugo-Dz/spritefusion-sprite-normals). It is free and runs on your computer.
- **MagicPixel** and **Aseprite** were mentioned, without enough detail to judge.

## The pipeline, first version

1. **Choose one mechanic** and write a page: what the player does, the camera, the look, and what is out of scope.
2. **Set up the project:** Vite, TypeScript, Three.js and Git. Keep game rules separate from drawing code, and use a seeded random generator so a run can be repeated.
3. **Make it playable with plain boxes.** No art until it is fun. Ask for sliders for speed, gravity and similar values, so you can tune the feel yourself.
4. **Let the agent check its own work.** The [wizard sandbox](https://www.reddit.com/r/aigamedev/comments/1y7fzyl/i_used_fable_52_to_make_this_wizard_sandbox_game/) was run without a window, with before and after screenshots of the same view and frame time measured.
5. **Fix the look with one target picture.** Make a concept image, build one small scene to match it, and have a [separate critic](https://github.com/achimala/dream-loop) compare the two.
6. **Make the assets**, by one of these routes:
   - **3D:** concept picture → code, or Tripo or Hunyuan in separate parts → Blender (delete hidden faces, reduce, bake, set scale and origin) → GLB → compress → load in the game.
   - **2D:** reference character → frames → remove background → same size, palette and pixel grid → sprite sheet → load in the game.
7. **Add movement, effects and sound.** The agent cannot hear, so judge every sound yourself.
8. **Measure and publish.** Test on a real phone, then upload a ZIP file to itch.io.

### Numbers to aim for

- **CrazyGames** allows a [first download of 50 MB](https://docs.crazygames.com/requirements/technical/), or 20 MB to appear on its mobile home page.
- **Poki** says players leave if loading [takes more than 10 seconds](https://sdk.poki.com/requirements), and blocks requests to other websites by default.
- **Models:** Over the Edge uses about 10,000 triangles per car, and its maker thinks 3,000 is possible. A [foliage workflow](https://www.reddit.com/r/TopologyAI/comments/1y1xp6n/i_built_a_workflow_that_turns_photos_into/) uses 500, 250 and 100 triangles for a flower at three distances. That one is for Unity, but the method carries over.

### What it cost others

- The foliage pack: $4 of images, $3 of models, and about 8 hours of agent time on a Claude Max plan.
- A [tornado scene](https://www.reddit.com/r/TopologyAI/comments/1ygeuvf/claude_sonnet_made_this_tornado_scene_in_threejs/): about $11 and an hour and a half.
- Voltane: two months of work for 11 levels and 21 cars. Its cost was not given.

These are the makers' own figures.

## What to research

These are the gaps, most important first. Add what you find with **Edit** on this page: paste links into the Sources box, one per line. The links below all open in this app's reader or are listed on YouTube. I have not watched the videos.

**If you only have an hour,** do 1, 2 and 3.

### 1. From a generated model to a fast web model

**The biggest gap.** People name Tripo and Blender, but almost nobody shows the settings. None of the 395 items covers the usual tools for compressing models for the web.

- **Look for:** someone going all the way from Tripo or Hunyuan to a game in the browser, with triangle counts and file sizes before and after.
- **Search for:** `Tripo Blender GLB three.js optimize`, `gltf-transform game assets`, `AI model retopology bake normal map`

```
https://www.youtube.com/watch?v=dzDgLvjT3zY
https://www.youtube.com/watch?v=fBH8SYA1aTI
https://www.youtube.com/watch?v=3VwOOwgId50
https://gltf-transform.dev/cli
https://github.com/donmccurdy/glTF-Transform
https://threejs.org/manual/pages/load-gltf.html
https://www.tripo3d.ai/product-doc/getting-started/pricing-credits
```

### 2. Consistent 2D characters and animation

We have opinions about tools, but no complete method.

- **Look for:** a walk cycle made with AI, showing the clean-up as well as the result. Side-by-side tests of PixelLab, Retro Diffusion, GPT Image and Nano Banana.
- **Search for:** `AI sprite sheet consistent character walk cycle`, `PixelLab Claude Code`, `Retro Diffusion vs PixelLab`

```
https://www.pixellab.ai/mcp
https://www.youtube.com/watch?v=q9z2Vhpz-Z8
https://community.openai.com/t/developing-sprite-sheets-with-gpt-image-2/1379831
https://dev.to/alanwest/how-to-stop-getting-garbage-sprite-sheets-from-ai-image-generators-3pli
https://dev.to/kenjidev9662/practical-workflow-for-ai-pixel-art-gemini-2d-animation-experiment-21le
https://github.com/blendi-remade/sprite-sheet-creator
```

### 3. Full build walkthroughs

We have many finished games and few that show how they were made. The first link is a set of 82 agent skills for game development, including Three.js scenes, model loading, Phaser and play testing.

- **Look for:** videos that show prompts, mistakes and fixes. Prefer long ones over "one prompt" demos.
- **Search for:** `Claude Code three.js game tutorial`, `Claude Code Phaser 4 game`

```
https://github.com/gamedev-skills/awesome-gamedev-agent-skills
https://www.youtube.com/watch?v=ErXOEkNMImU
https://www.youtube.com/watch?v=oYoi67-O1B8
https://www.youtube.com/watch?v=urtH2VynIfA
https://www.youtube.com/watch?v=dP8yHfIQHSE
https://www.youtube.com/watch?v=SRJIccNbnh0
```

### 4. Claude working in Blender

Two routes exist: the connector built by Blender's own developers, and the community one. We need to know which works better with Claude Code.

- **Look for:** setup on Windows, prompts that give clean models, and what goes wrong.
- **Search for:** `Blender MCP Claude Code game asset`, `official Blender MCP vs blender-mcp`

```
https://claude.com/resources/tutorials/using-the-blender-connector-in-claude
https://github.com/ahujasid/mcp-for-blender
https://github.com/EL4CTEO/rust-blender-mcp
https://www.youtube.com/watch?v=i-2NlEHaGjI
```

### 5. Animating characters for the web

Moving a Mixamo animation onto a different skeleton is a known trouble spot. Nothing we found covers Tripo's skeletons.

- **Look for:** Tripo's automatic skeleton with Mixamo animations, and mixing walk, run and attack in Three.js.
- **Search for:** `Tripo rig Mixamo retarget`, `three.js AnimationMixer blend walk run`

```
https://threejs.org/manual/pages/animation-system.html
https://jvinhit.github.io/blog/threejs-17-rigging-and-animation-mixer/
https://discourse.threejs.org/t/fixing-skeletonutils-retarget-and-retargetclip-functions/65149
```

### 6. The 2D framework choice

Only needed if you want to make a 2D game.

- **Look for:** people using Phaser 4 with an AI agent, and whether its skills stop the agent writing old Phaser 3 code.
- **Search for:** `Phaser 4 Claude Code`, `KAPLAY vs Phaser 4`

```
https://github.com/phaserjs/skills
https://github.com/phaserjs/phaser
https://docs.phaser.io/phaser/getting-started/what-is-phaser
```

### 7. Speed, especially on phones

- **Look for:** real measurements from a game, not general tips.
- **Search for:** `three.js draw calls mobile game`, `three.js game memory iPhone Safari`

```
https://www.utsubo.com/blog/threejs-best-practices-100-tips
https://discourse.threejs.org/t/what-are-your-best-practices-for-keeping-three-js-scenes-performant-on-mobile-devices/95775
https://threejs.org/manual/pages/optimize-lots-of-objects.html
https://threejs.org/manual/pages/cleanup.html
```

### 8. Automatic play testing

- **Look for:** an agent that plays the game with scripted input and reads the game's state, rather than only comparing pictures.
- **Search for:** `Playwright three.js game test`, `Claude Code playtest browser game`

```
https://playwright.dev/docs/test-snapshots
https://momentic.ai/resources/the-definitive-guide-to-webgl-and-canvas-test-automation-from-pixels-to-pipelines
```

### 9. Publishing and rights

- **Look for:** each site's rules on AI-made content, which we have not found, and the licences of Tripo, Hunyuan and PixelLab.
- **Search for:** `itch.io generative AI disclosure`, `CrazyGames AI generated games policy`, `Hunyuan 3D licence commercial`

```
https://itch.io/docs/creators/html5
https://docs.crazygames.com/requirements/technical/
https://sdk.poki.com/requirements
https://www.tripo3d.ai/terms
```

### Broader places to follow

These bring in more, but with more noise. Give the subreddit a word to filter by, such as `game`. The channel teaches Three.js and Blender.

```
r/threejs
@WawaSensei
```

## What makes a good source

- **It shows the steps:** settings, prompts, file sizes, and what failed.
- **It ends in a playable game,** not only a video clip.
- **It is recent.** For Phaser, make sure it covers version 4. For Three.js, check the release it uses.
- **It says who pays.** Much of the Tripo and Higgsfield material is sponsored or carries affiliate links.

Four or five strong sources per topic are enough. For each video, the app can prepare a request for Gemini, as before.

## The skills this became

One skill per part of the work, so each loads only when needed:

1. **Web game setup:** the starting project, the first playable version, tuning sliders.
2. **3D assets for the web:** picture → Tripo or code → Blender → small GLB, with limits to check against.
3. **2D assets:** consistent characters, frames, tilesets, clean-up.
4. **Look and feel:** target picture, critic, light, effects.
5. **Check and publish:** screenshots, scripted play, speed, upload.

The research list follows these: topics 1, 4 and 5 feed the 3D skill, 2 feeds the 2D skill, 3 and 6 feed the setup skill, and 7 to 9 feed the last one. Look and feel already has the most material.
