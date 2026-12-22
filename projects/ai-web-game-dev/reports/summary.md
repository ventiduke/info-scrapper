- **Three.js is the common choice for 3D browser games built with an agent, and it holds up.** People stay because models know JavaScript well, nothing needs installing, a link is enough to share, and the agent can test its work in a browser [#140](https://www.reddit.com/r/aigamedev/comments/1ym12nc/whats_the_point_of_making_threejs_games/) [#143](https://www.reddit.com/r/aigamedev/comments/1xyy13i/ive_been_building_autosprite_for_almost_a_year/) [#151](https://www.reddit.com/r/aigamedev/comments/1wvfdq9/whats_up_with_the_obsession_with_threejs_lately/). One developer moved a rally game to Godot, got it running well, and came back: maintaining two versions was a headache, and many of the speed problems turned out to be fixable in Three.js [#138](https://www.reddit.com/r/aigamedev/comments/1xywm24/i_ported_my_threejs_rally_game_to_godot_got_it/).
- **The best documented asset chain is image, Tripo, Python split, Mixamo, Blender, Three.js.** One team describes every step, and says nearly all of it can be run by Claude [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
- **Models straight from a generator are not ready for a game.** They need fewer triangles, corrected scale and orientation, and often baked textures. How much repair this takes is the main disagreement in the collection.
- **For 2D characters, 3D is the most reliable source of consistency.** Several people build one 3D model, render it from a fixed camera, then use or redraw the frames [#26](https://www.youtube.com/watch?v=BMd6t9S2vDw) [#97](https://github.com/Sunghwan0112/spritecast) [#144](https://www.reddit.com/r/aigamedev/comments/1u363gx/what_is_the_best_method_to_generate_the_most/) [#156](https://www.reddit.com/r/aigamedev/comments/1xs16kc/spritecast_game_sprites_at_your_games_exact/). Asking an image model for a whole sprite sheet in one prompt usually drifts [#83](https://dev.to/alanwest/how-to-stop-getting-garbage-sprite-sheets-from-ai-image-generators-3pli) [#144](https://www.reddit.com/r/aigamedev/comments/1u363gx/what_is_the_best_method_to_generate_the_most/) [#203](https://www.reddit.com/r/aigamedev/comments/1ygrjqd/my_ai_sprite_pipeline_notes_2d_prerendered_25d_3d/).
- **Slow games were rarely slow for the reason people expected.** Causes included a small on-screen meter redrawn every frame [#47](https://www.reddit.com/r/threejs/comments/1yk7ul7/coping_with_mobile_performance/), characters made of 24 separate pieces [#88](https://www.reddit.com/r/threejs/comments/1wqbiru/i_made_a_game_using_claude_whole_game_sonnet_5/), and blur effects over the canvas [#50](https://www.reddit.com/r/threejs/comments/1yela6a/i_shipped_a_3d_mobile_game_built_with_react/). Measure first.
- **An agent that can see and play the game does much better work.** Screenshots catch what looks wrong, scripted play catches what is broken, and neither judges whether it is fun [#162](https://www.reddit.com/r/ClaudeGameDev/comments/1vz74j8/i_claude_coded_a_multiplayer_threejs_browser_tank/) [#215](https://www.reddit.com/r/ClaudeGameDev/comments/1xvpqng/72hour_game_jam_with_claude_code_blender_threejs/).

## Choosing a framework

**3D.** Three.js draws the scene but is not a full engine, so physics, input and game rules are yours to add [#71](https://github.com/majidmanzarpour/threejs-procedural-dungeon). Projects commonly pair it with Vite and the Rapier physics library [#5](https://www.reddit.com/r/aigamedev/comments/1xgcszc/9_days_ago_i_posted_the_game_i_built_with_opus_55/) [#58](https://www.youtube.com/watch?v=oYoi67-O1B8) [#70](https://github.com/majidmanzarpour/threejs-game-skills). The complaints are the missing level editor and asset handling that gets messy as a game grows [#181](https://www.reddit.com/r/aigamedev/comments/1xxhbr3/do_u_guys_think_its_worth_switching_to_three_js/).

**2D.** The evidence for Phaser is thinner than for Three.js. The best comparison built the same runner three times: Phaser won on performance, Safari support, scene resets and fewer AI mistakes; KAPLAY was easiest to start with; Excalibur had a good debugger [#20](https://www.youtube.com/watch?v=fv4KhkjMr34). That video promotes a packaging tool. Two complete Phaser examples support the choice, though both advertise their maker's product or skill pack [#65](https://www.youtube.com/watch?v=SRJIccNbnh0) [#90](https://www.youtube.com/watch?v=gDRixKiXOI4).

**Godot instead?** In one same-prompt test, Godot took twice as long and used 70% more tokens for similar quality [#170](https://www.reddit.com/r/aigamedev/comments/1y65fog/threejs_vs_godot/). That is a single small game.

## Making 3D assets

People use three approaches, often in one game:

| Approach | Works best for | Main weakness |
|---|---|---|
| Agent writes Three.js code | Effects, simple scenery, stylised vehicles, many copies | Looks simpler than modelled assets [#89](https://www.youtube.com/watch?v=Blu9ZDyThY4) |
| Agent drives Blender | Modular, mechanical or exact parts [#38](https://www.reddit.com/r/aigamedev/comments/1yh3ka1/imageto3d_vs_blender_mcp_which_is_actually_better/) | Characters, especially hands [#46](https://www.reddit.com/r/ClaudeCode/comments/1xd2pam/what_are_your_tips_for_creating_assets_via/); heavy token use [#22](https://www.reddit.com/r/ClaudeCode/comments/1xc130o/i_think_im_most_impressed_by_the_claude_to/) |
| Image to 3D (Tripo, Meshy, Hunyuan) | Complicated shapes, characters, props [#38](https://www.reddit.com/r/aigamedev/comments/1yh3ka1/imageto3d_vs_blender_mcp_which_is_actually_better/) | Dense or broken geometry, fused parts [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/) [#205](https://www.reddit.com/r/Tripo_ai/comments/1vo3bdk/trying_codex_and_tripo_ai_for_animestyle_3d/) |

**Tripo is mentioned most and usually preferred for low-polygon work** [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk) [#35](https://www.reddit.com/r/aigamedev/comments/1xh4w6k/for_3d_assets_does_using_a_pipeline_of_tools/) [#184](https://www.reddit.com/r/Tripo_ai/comments/1x9vq4w/tripo_ai_refused_a_refund_with_zero_usage/). Treat the praise with care: the most polished tutorials are by affiliates [#9](https://www.youtube.com/watch?v=mbBNQXuJ6_I) [#12](https://www.youtube.com/watch?v=zGi4XE02S4w) [#76](https://www.youtube.com/watch?v=dzDgLvjT3zY), and the fullest review came from someone given a free subscription [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/). Even that reviewer recommends it only for stylised low-poly models.

**Hunyuan 3D is the cheaper route**, but one creator needed far more retries and more repair than with Tripo [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk).

## Making 2D assets

Image models treat a sprite sheet as a picture, not a grid [#83](https://dev.to/alanwest/how-to-stop-getting-garbage-sprite-sheets-from-ai-image-generators-3pli). What helps is one approved reference, small batches, a flat background, one ground line and one fixed palette [#34](https://www.reddit.com/r/aigamedev/comments/1xry4oc/could_you_recommend_the_best_ai_for_generating/) [#63](https://www.youtube.com/watch?v=fVYXAHkuVQ4) [#203](https://www.reddit.com/r/aigamedev/comments/1ygrjqd/my_ai_sprite_pipeline_notes_2d_prerendered_25d_3d/). Generated effects are a brighter spot: drawing them in code, then reviewing contact sheets, works well [#13](https://www.reddit.com/r/ClaudeGameDev/comments/1y9ashi/how_to_make_good_pixel_art_effects_with_claude/) [#74](https://github.com/patch-gg/pixelfx).

No source shows a generated walk cycle that was checked and found fully consistent. Demonstrations look good, but commenters often point to choppy or broken frames [#155](https://www.reddit.com/r/aigamedev/comments/1y8jq52/drawing_game_sprites_over_a_plain_3d_mannequin/) [#143](https://www.reddit.com/r/aigamedev/comments/1xyy13i/ive_been_building_autosprite_for_almost_a_year/).

## Animation

Mixamo is the usual free route for humanoids. The most useful single tip is to generate the character in a wide A-pose, because Mixamo rejected Tripo's default stance [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/). Retargeting between different skeletons caused days of work for one developer [#59](https://www.reddit.com/r/Tripo_ai/comments/1sto0d8/question_about_rig_and_animation/). Skills built for 3D worlds also say motion is where they break, and suggest avoiding climbing, grabbing and close hand contact [#73](https://github.com/StarKnightt/world-taste).

## Where people disagree

- **One view or several?** Several views avoid an invented back, but making views that match each other can take longer than the model itself. Mixing up their order gave one user a head on both sides [#186](https://www.reddit.com/r/Tripo_ai/comments/1ufuo74/single_image_vs_multiview_in_tripo_where_each_one/).
- **Tripo's built-in rigging.** A tutorial and one skill use it [#76](https://www.youtube.com/watch?v=dzDgLvjT3zY) [#70](https://github.com/majidmanzarpour/threejs-game-skills); others say it is not worth using yet, or that Mixamo is simpler [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/) [#59](https://www.reddit.com/r/Tripo_ai/comments/1sto0d8/question_about_rig_and_animation/).
- **Does automated visual polish work?** Some report clear gains from a separate critic comparing screenshots with real photos [#1](https://www.reddit.com/r/TopologyAI/comments/1y97aoz/claude_sonnet_built_an_endless_steam_train_ride/) [#73](https://github.com/StarKnightt/world-taste). Others see tech demos with little game underneath [#18](https://www.reddit.com/r/threejs/comments/1vebu74/build_with_threejs_and_claude_code_agentic_loops/) [#164](https://www.reddit.com/r/aigamedev/comments/1ycezsm/ok_maybe_im_crazy_but_i_saw_the_iron_man_trailer/).

## Common problems

| Problem | What fixed it |
|---|---|
| Model turns white after export | Procedural Blender materials do not export; bake them to textures [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI) |
| Blender splits a prop sheet into thousands of shards | Split by position with a Python script instead [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/) |
| Simplified model no longer lines up | Retopology reset its position and scale; realign before baking [#9](https://www.youtube.com/watch?v=mbBNQXuJ6_I) [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk) |
| Low frame rate with many objects | Merge static pieces, use instancing, lower pixel ratio [#50](https://www.reddit.com/r/threejs/comments/1yela6a/i_shipped_a_3d_mobile_game_built_with_react/) [#69](https://www.youtube.com/watch?v=NGMXRNxV9Yo) |
| Freeze when something first appears | Prepare shaders behind the loading screen [#40](https://www.reddit.com/r/threejs/comments/1x0yqin/i_made_an_app_that_runs_threejs_games_on_100/) [#50](https://www.reddit.com/r/threejs/comments/1yela6a/i_shipped_a_3d_mobile_game_built_with_react/) |
| Tripo credits do not work from the agent | Website plans and the API are billed separately [#184](https://www.reddit.com/r/Tripo_ai/comments/1x9vq4w/tripo_ai_refused_a_refund_with_zero_usage/) |

## What is changing

Low-polygon generation with cleaner quads is recent, and is the feature people talk about most [#192](https://www.reddit.com/r/Tripo_ai/comments/1vrxppz/we_just_shipped_tripo_p20_preview_it_is_a_major/). WebGPU is used by ambitious projects [#5](https://www.reddit.com/r/aigamedev/comments/1xgcszc/9_days_ago_i_posted_the_game_i_built_with_opus_55/) [#7](https://www.reddit.com/r/aigamedev/comments/1y7fzyl/i_used_fable_52_to_make_this_wizard_sandbox_game/), while the largest Three.js skill set keeps WebGL as its default [#70](https://github.com/majidmanzarpour/threejs-game-skills). Prices and model names change quickly, so check them before you buy.

## How far to trust this

The collection has 221 items, 31 of them videos. The videos are known only from notes written by another AI, most of which say the video was partly watched. GitHub pages describe themselves in the best light, and many posts promote the author's own tool. Some topics are thin:

- **Compressed models in Three.js:** the sources cover making them, not the loader set-up needed to read them.
- **Testing a canvas game with screenshots:** Playwright's page covers ordinary web pages [#91](https://playwright.dev/docs/test-snapshots), and an article whose address promises canvas testing no longer covers it [#92](https://momentic.ai/resources/the-definitive-guide-to-webgl-and-canvas-test-automation-from-pixels-to-pipelines).
- **Who owns generated assets:** nobody gives a sourced legal answer.
