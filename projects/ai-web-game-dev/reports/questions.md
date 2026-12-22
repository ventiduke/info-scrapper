## When should a browser game use Three.js, and when Phaser or another 2D framework?

**Use Three.js if the world is 3D, and Phaser if it is flat.** The evidence for Three.js is strong; for Phaser it is thinner.

- **Three.js:** models know it well, and the agent can run and check it in a browser [#140](https://www.reddit.com/r/aigamedev/comments/1ym12nc/whats_the_point_of_making_threejs_games/) [#143](https://www.reddit.com/r/aigamedev/comments/1xyy13i/ive_been_building_autosprite_for_almost_a_year/) [#151](https://www.reddit.com/r/aigamedev/comments/1wvfdq9/whats_up_with_the_obsession_with_threejs_lately/). You add physics and rules yourself, because it only draws [#71](https://github.com/majidmanzarpour/threejs-procedural-dungeon). Large projects miss a level editor [#181](https://www.reddit.com/r/aigamedev/comments/1xxhbr3/do_u_guys_think_its_worth_switching_to_three_js/).
- **Phaser:** the best of three in a same-game comparison, with better performance, Safari support and fewer AI errors [#20](https://www.youtube.com/watch?v=fv4KhkjMr34). Being code only suits an agent [#54](https://www.reddit.com/r/ClaudeCode/comments/1q38fx1/using_claude_codecodex_to_build_phaser_games_as_a/).
- **KAPLAY:** easier for a small jam game, weaker at scale [#20](https://www.youtube.com/watch?v=fv4KhkjMr34).
- **2D art in Three.js** also works: flat planes and an orthographic camera [#87](https://www.youtube.com/watch?v=dP8yHfIQHSE).
- **Godot:** worth it if you need an editor. One port ran well, but its maker returned to Three.js, because two versions were a burden and many of the speed problems could be fixed where they were [#138](https://www.reddit.com/r/aigamedev/comments/1xywm24/i_ported_my_threejs_rally_game_to_godot_got_it/).

## What are the exact steps, settings and commands to take a model from a reference image through Tripo or Hunyuan and Blender to an optimised GLB running in Three.js?

**Image, generate, split, rig, repair, bake, export, compress, load.** Section 4 of the guide has the full version.

1. **Image:** wide A-pose for characters, arms 40 degrees out; a "showroom floor" for props [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
2. **Generate:** Tripo's low-polygon mode, with front, left, back and right views for main characters [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/) [#179](https://www.reddit.com/r/Tripo_ai/comments/1xvu0g5/how_to_get_good_topology_from_tripo/).
3. **Split** props by floor position in Python, not by loose parts [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
4. **Rig:** free rig check, then Mixamo with a geometry-only FBX about 1.78 m tall [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
5. **Blender:** scale, feet on the ground, joints, then bake detail with a cage of about 0.06 [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI) [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
6. **Export** `.glb` with visible objects only and WebP textures [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI).
7. **Compress** [#78](https://github.com/donmccurdy/glTF-Transform):

```
gltf-transform inspect hero.glb
gltf-transform optimize hero.glb hero-web.glb --compress draco --texture-compress webp
```

8. **Load** with `GLTFLoader` and print the scene's parts [#79](https://threejs.org/manual/pages/load-gltf.html).

**With Hunyuan:** split the character into parts at the image stage, assemble in Blender, and expect retopology to detach parts and reset positions. One creator made a 36,000-triangle character this way in just over a day, almost free [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk).

**What was missing:** no source shows how to set up the Three.js decoders for Draco, Meshopt or KTX2 files. The [web-3d-assets skill](https://ventiduke.github.io/info-scrapper/#/p/ai-web-game-dev/skills/web-3d-assets) now covers it, tested on Three.js 0.188.

## When is it better to have the agent build models in code than to generate them with Tripo, Meshy or Hunyuan?

**Use code or Blender scripts for modular, mechanical, blocky and repeated things. Generate complicated shapes, creatures and characters** [#38](https://www.reddit.com/r/aigamedev/comments/1yh3ka1/imageto3d_vs_blender_mcp_which_is_actually_better/). Most games can mix both.

- **Code wins** when you need exact sizes, moving parts, very small files or many variations. An art director spent two days on Meshy, then went back to cars built in code [#6](https://www.reddit.com/r/aigamedev/comments/1ygyo3u/over_the_edge_i_think_ive_reached_the_most/). Another project keeps 81 models as scripts that rebuild in about 15 seconds [#88](https://www.reddit.com/r/threejs/comments/1wqbiru/i_made_a_game_using_claude_whole_game_sonnet_5/).
- **Generation wins** on organic shapes, and saves tokens. Agents driving Blender struggle with people [#46](https://www.reddit.com/r/ClaudeCode/comments/1xd2pam/what_are_your_tips_for_creating_assets_via/) and can use up a plan [#22](https://www.reddit.com/r/ClaudeCode/comments/1xc130o/i_think_im_most_impressed_by_the_claude_to/) [#35](https://www.reddit.com/r/aigamedev/comments/1xh4w6k/for_3d_assets_does_using_a_pipeline_of_tools/).
- **A useful middle way:** ask the agent to make a tool that makes the asset, then use the tool [#35](https://www.reddit.com/r/aigamedev/comments/1xh4w6k/for_3d_assets_does_using_a_pipeline_of_tools/).
- **Not everyone is satisfied.** An eight-year developer found generated models too inconsistent and models by hand [#182](https://www.reddit.com/r/gamedev/comments/1yocnm3/after_8_years_of_gamedev_i_made_a_game_with_ai_im/).

## Which tools give consistent 2D characters, animation frames and tilesets, and what clean-up do they need?

**No tool gives reliable finished animation. The steadiest method is to render frames from one 3D model** [#26](https://www.youtube.com/watch?v=BMd6t9S2vDw) [#97](https://github.com/Sunghwan0112/spritecast) [#144](https://www.reddit.com/r/aigamedev/comments/1u363gx/what_is_the_best_method_to_generate_the_most/) [#156](https://www.reddit.com/r/aigamedev/comments/1xs16kc/spritecast_game_sprites_at_your_games_exact/).

| Need | Option | Expect to fix |
|---|---|---|
| Many directions | 3D model, fixed camera, optional redraw with SpriteCast [#97](https://github.com/Sunghwan0112/spritecast) | Thin held items, choppy eight-frame cycles [#155](https://www.reddit.com/r/aigamedev/comments/1y8jq52/drawing_game_sprites_over_a_plain_3d_mannequin/) |
| Side view | One approved image, then frame by frame [#82](https://community.openai.com/t/developing-sprite-sheets-with-gpt-image-2/1379831) [#83](https://dev.to/alanwest/how-to-stop-getting-garbage-sprite-sheets-from-ai-image-generators-3pli) | Background, size, foot line, palette |
| Motion from video | Short clip with matching first and last frame [#144](https://www.reddit.com/r/aigamedev/comments/1u363gx/what_is_the_best_method_to_generate_the_most/) | Background, frame choice |
| All-in-one | AutoSprite | Mixed user reports on size and colour shifts [#143](https://www.reddit.com/r/aigamedev/comments/1xyy13i/ive_been_building_autosprite_for_almost_a_year/) |
| Tilesets | PixelLab [#28](https://www.youtube.com/watch?v=q9z2Vhpz-Z8) [#81](https://www.pixellab.ai/mcp) | Touch-up, a three-by-three repeat test |
| Effects | Code, using pixelfx or similar [#74](https://github.com/patch-gg/pixelfx) | Colour on bright scenes |

**Clean-up, in order:** remove the background from the edges inward, use one scale for all frames, place the pivot at the feet, reduce with nearest-neighbour, lock one palette, compare the last frame with the first [#63](https://www.youtube.com/watch?v=fVYXAHkuVQ4) [#83](https://dev.to/alanwest/how-to-stop-getting-garbage-sprite-sheets-from-ai-image-generators-3pli) [#203](https://www.reddit.com/r/aigamedev/comments/1ygrjqd/my_ai_sprite_pipeline_notes_2d_prerendered_25d_3d/). A team working with PixelLab found that art passing every automatic check could still fail on sight [#180](https://www.reddit.com/r/aigamedev/comments/1w91z1v/we_replaced_our_artistdriven_sprite_workflow_with/).

3D is not a cure for everything: one commenter said it broke down for a fighting game's complicated movement [#26](https://www.youtube.com/watch?v=BMd6t9S2vDw).

## How do people rig and animate characters for the web, and what goes wrong when retargeting?

**Most use Mixamo for humanoids, because it is free and one set of clips can serve every character on the same skeleton** [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).

What goes wrong:

- **Rejected characters:** arms too close to the body. Generate a wide A-pose [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
- **Wrong height or direction:** a Tripo rig with Mixamo clips needed offsets and took two days to script. A commenter found rigging in Mixamo simpler [#59](https://www.reddit.com/r/Tripo_ai/comments/1sto0d8/question_about_rig_and_animation/).
- **Smeared shoulders:** likely because the mesh is not in the pose the tool expects [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
- **Clipping arms, twisted wrists, bent fingers, floating feet:** normal after retargeting, and fixed by hand [#62](https://www.youtube.com/watch?v=g-cu5h0UH6M).
- **Sliding feet:** match speed to stride length [#73](https://github.com/StarKnightt/world-taste).
- **Fused hands, skirts and props:** change the image or make parts separately [#205](https://www.reddit.com/r/Tripo_ai/comments/1vo3bdk/trying_codex_and_tripo_ai_for_animestyle_3d/).

Tripo's own rigging gets mixed reviews: used in one full tutorial [#76](https://www.youtube.com/watch?v=dzDgLvjT3zY), judged not yet worth using in the fullest review [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/). For non-humanoids, Mixamo does not apply [#156](https://www.reddit.com/r/aigamedev/comments/1xs16kc/spritecast_game_sprites_at_your_games_exact/), and one Three.js skill set uses Tripo's rig for creatures [#70](https://github.com/majidmanzarpour/threejs-game-skills).

## How does the agent check its own work in the browser: screenshots, frame time, scripted play?

**It runs the game, reads the console, photographs fixed cameras, and plays through with real inputs.**

- **Screenshots:** same cameras every time, beside references, judged by a separate agent [#1](https://www.reddit.com/r/TopologyAI/comments/1y97aoz/claude_sonnet_built_an_endless_steam_train_ride/) [#73](https://github.com/StarKnightt/world-taste). One developer said a visual comparison loop was the only thing that worked for looks [#162](https://www.reddit.com/r/ClaudeGameDev/comments/1vz74j8/i_claude_coded_a_multiplayer_threejs_browser_tank/).
- **Automatic failures:** page not loading, no canvas, errors, a blank picture, a camera under the ground [#73](https://github.com/StarKnightt/world-taste).
- **Frame time:** measure on a real graphics card. Without one, the pictures are right but the speed is meaningless [#73](https://github.com/StarKnightt/world-taste).
- **Scripted play:** a bot with the real controls [#89](https://www.youtube.com/watch?v=Blu9ZDyThY4), or thousands of quick runs of the rules alone [#90](https://www.youtube.com/watch?v=gDRixKiXOI4).
- **Live tools:** LiveLoop gives the agent errors, state and a picture, and lets it press keys. A person must click Play first, because scripted clicks cannot unlock sound or mouse capture [#219](https://www.reddit.com/r/ClaudeGameDev/comments/1x5697t/i_built_liveloop_with_claude_code_claude_can_see/). The author makes it.

**For exact picture comparison,** Playwright has `toHaveScreenshot`, with a default tolerance of 0.2 per pixel. Pictures differ between computers, so compare on the same one [#91](https://playwright.dev/docs/test-snapshots). Its page says nothing about canvas games. A moving game will need a way to pause at a fixed frame.

**What agents cannot check:** feel, pacing and sound [#7](https://www.reddit.com/r/aigamedev/comments/1y7fzyl/i_used_fable_52_to_make_this_wizard_sandbox_game/) [#215](https://www.reddit.com/r/ClaudeGameDev/comments/1xvpqng/72hour_game_jam_with_claude_code_blender_threejs/).

## What triangle, draw call, texture and download budgets do people use for desktop and mobile browsers?

**There is no agreed standard. These are figures from people's own projects:**

| Target | Triangles | Draw calls | Notes |
|---|---|---|---|
| $100 handheld, 60 fps | About 10,000 visible | 100 | No shadows or post-processing [#40](https://www.reddit.com/r/threejs/comments/1x0yqin/i_made_an_app_that_runs_threejs_games_on_100/) |
| Recent phones | 400,000 | 150 | Heroes about 750 KB each [#56](https://www.reddit.com/r/threejs/comments/1xvq8rk/i_shipped_a_3v3_tactical_shooter_to_iphone_and/) |
| 3D effects only | – | 45 desktop, 20 mobile, on top of the scene | From a skill set [#70](https://github.com/majidmanzarpour/threejs-game-skills) |

- **Main character:** 36,000 triangles in one finished example [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk); one skill set asks Tripo for up to 40,000 [#70](https://github.com/majidmanzarpour/threejs-game-skills).
- **Simple prop:** 500 or fewer [#61](https://www.youtube.com/watch?v=i-2NlEHaGjI).
- **Grass blade:** 18 triangles, with three detail levels for flowers. That project is in Unity [#10](https://www.reddit.com/r/TopologyAI/comments/1y1xp6n/i_built_a_workflow_that_turns_photos_into/).
- **Textures:** 1K per model in one browser chain [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/), at most 2K in an optimisation talk [#2](https://www.youtube.com/watch?v=dc5iJVInpPY).
- **Download:** under 8 MB per model [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/). One complete small game was about 4 MB [#89](https://www.youtube.com/watch?v=Blu9ZDyThY4), and a stripped-down Phaser was 231 KB compressed [#90](https://www.youtube.com/watch?v=gDRixKiXOI4).

**Draw calls usually matter before triangles.** One game went from about 1,500 to under 200 by merging pieces [#88](https://www.reddit.com/r/threejs/comments/1wqbiru/i_made_a_game_using_claude_whole_game_sonnet_5/).

## What does a small browser game cost in tokens and asset credits, and who owns the generated assets?

**Assets for a small game can cost a few dollars. The agent's usage is the larger and less predictable part.**

**Assets:**
- Tripo's page lists 200 free credits a month, and paid plans from $5 to $90 a month [#80](https://www.tripo3d.ai/product-doc/getting-started/pricing-credits). One team paid 20 to 30 credits per model, at about a cent each [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
- Low-polygon P2.0 generation costs 100 credits, against 15 for the dense H3.1. The free plan includes two P2.0 trials and exports only the older H2.5 models [#80](https://www.tripo3d.ai/product-doc/getting-started/pricing-credits).
- The API is billed separately from the website plan [#184](https://www.reddit.com/r/Tripo_ai/comments/1x9vq4w/tripo_ai_refused_a_refund_with_zero_usage/).
- Redrawn sprites: about $0.12 for a side walk to $3 for eight directions, by the tool maker's own figures [#97](https://github.com/Sunghwan0112/spritecast).
- A foliage pack: $4 of images and $3 of models, plus about eight hours of agent time [#10](https://www.reddit.com/r/TopologyAI/comments/1y1xp6n/i_built_a_workflow_that_turns_photos_into/).

**Agent usage:** two pixel effects came to about $6.40 at API prices [#60](https://www.youtube.com/watch?v=gjrvp1kwj1I). A large walkable Rome took about 96 hours of agent time and $29 of a plan [#3](https://www.youtube.com/watch?v=ErXOEkNMImU). Blender modelling is the heaviest use people report [#22](https://www.reddit.com/r/ClaudeCode/comments/1xc130o/i_think_im_most_impressed_by_the_claude_to/) [#35](https://www.reddit.com/r/aigamedev/comments/1xh4w6k/for_3d_assets_does_using_a_pipeline_of_tools/).

**Ownership:** check each tool, and keep the terms you signed up under.
- **Tripo, free plan:** the page says commercial use needs attribution, and that the rights belong to Tripo [#80](https://www.tripo3d.ai/product-doc/getting-started/pricing-credits).
- **Tripo, paid:** the page ties both ownership and full commercial use to the model being set to private [#80](https://www.tripo3d.ai/product-doc/getting-started/pricing-credits). That is easy to miss.
- **Image and music models** can forbid commercial use. One developer rejected three for that reason [#90](https://www.youtube.com/watch?v=gDRixKiXOI4).
- **Mixamo:** fine inside a game, but do not share the raw files [#73](https://github.com/StarKnightt/world-taste).

No source gives a legal answer on copyright in AI-made work. Some developers state AI use on their Steam pages [#182](https://www.reddit.com/r/gamedev/comments/1yocnm3/after_8_years_of_gamedev_i_made_a_game_with_ai_im/) [#216](https://www.reddit.com/r/ClaudeGameDev/comments/1xiynvz/most_are_mine_solo_threejs_game_with_claude_for/), and one feels unable to share their work for fear of a backlash [#125](https://www.reddit.com/r/aigamedev/comments/1wkveby/a_sad_reality_of_ai_assisted_gamedev/).
