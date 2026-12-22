---
name: web-game-pipeline
description: Builds browser games with the user in small, checked steps, including the 3D and 2D assets. Use when the user wants to start or extend a Three.js or Phaser game, bring a generated or Blender model into the browser, make sprites or tiles consistent, speed up a browser game, or check one before publishing. Not for Unity, Godot or Unreal projects, or ordinary websites.
---

# Web game pipeline

The user is the designer. You build, look at the result, and report. Keep a playable version working at all times.

## Before you start

1. Get the core action, camera, art style, target device and what is out of scope. If the user has not decided, ask about the device and camera first, because they set the budgets.
2. Choose Three.js for a 3D world and Phaser for a flat one, unless the project already uses something else.
3. Find out how you can run the game and see it. If you cannot take screenshots, say so and ask the user for them.
4. Agree a short asset list with a limit. Extra assets cost more than extra code.
5. Warn early about climbing, grabbing, close combat and cloth. They are the weakest areas for generated 3D.

## Project structure

- Keep game rules in files that never import the renderer, and step them at a fixed rate. They can then be tested without a browser.
- Use seeded randomness, so a failure can be replayed.
- Add test hooks early: named fixed cameras, a way to hide the interface, a way to pause at a chosen frame, and a self-play mode.
- Build a grey-box version that plays before adding art.

## Choosing how to make a 3D asset

- **Code or Blender scripts:** modular, mechanical, blocky or repeated things, and anything with exact sizes or moving parts.
- **Image to 3D:** characters, creatures and complicated shapes.
- **Free libraries:** common objects. Record the licence.

Ask before anything that spends credits. State the likely cost, make one test asset, and wait for approval before a batch.

## Blender scripts

- One unit is one metre. Put the origin at the centre of the base. Apply rotation and scale. Export with +Y up.
- Give each asset a triangle budget, and lower the default detail of round shapes.
- When running Blender without its window, pass `--python-exit-code 1` before `--python`. Otherwise a crashed script reports success.
- Check size, scale, up axis and floor contact by script. Then render the asset and look at it.
- Save the user's file before changing an open scene.

## Generated models

1. **Reference:** plain background. For characters use a wide A-pose with arms clear of the body, fingers spread and feet apart, because auto-riggers reject or distort other poses. Keep limbs and props separated, or they fuse.
2. **Views:** use several matching views for main characters. A single view leaves the back invented.
3. **Detail:** ask for the low-polygon mode, and check the real triangle count afterwards. It is often higher than requested.
4. **Several props in one model:** split them by position on the floor. Splitting by loose parts breaks generated meshes into fragments.
5. **Rigging:** run a free rig check first if there is one. If it fails, generate the model again instead of forcing it.
6. **Repair:** fix scale, direction and floor contact. Simplifying a model can reset its position, so realign it before baking.
7. **Baking:** bake procedural Blender materials to textures, because they export as white.
8. **Close-ups:** check each joint close up, from the front and at an angle. A full-body picture is too small to show a broken shoulder.

## Export and compression

- Keep the original, and compress a copy.
- Inspect the file first to see whether shape, textures or part count is the problem. Then fix that problem.
- Compressed files need matching decoders in Three.js. Read the current Three.js documentation for the set-up, and do not rely on memory.
- After compressing, load both versions and compare them, including every animation.
- Try each asset in a small test room before it goes in the game.

## Sprites and tiles

- Do not ask for a whole animation sheet in one prompt. Approve one reference, then make key poses, then the frames between.
- For characters seen from many directions, render frames from one animated 3D model with a fixed orthographic camera.
- Ask for a flat, strongly coloured background. Image models rarely give real transparency.
- Clean up in this order: remove the background from the edges inward, use one scale for all frames, align the feet, reduce with nearest-neighbour, apply one palette.
- Never scale or centre frames one by one. It makes the character pulse and slide.
- Test tiles repeated three by three.
- Play the result in the game before making more.

## Animation

- Use one skeleton for all humanoids, so clips can be shared.
- Set movement speed from stride length and steps per second. Check for sliding feet in slow motion.
- After retargeting, look at arms, wrists, fingers and feet.
- If two attempts at a rig fail, change the model or the method.

## Look and feel

- Work on one system at a time: terrain, light, water, plants, props, characters, polish.
- Compare fixed-camera screenshots with real references. Use a separate reviewer if you can, because builders are generous to their own work.
- Fix the worst problem first. Stop after about five rounds, and rethink if two rounds bring no clear gain.
- Fix shapes, materials and lighting before adding glow.

## Performance

Measure before changing anything, on the real target device. Then try, in this order:

1. Cap the pixel ratio.
2. Reduce draw calls: merge static parts that share a material, and use instancing for repeats.
3. Split large maps into chunks, so parts out of view can be skipped.
4. Use one shadow light, and make post-processing optional.
5. Prepare shaders during loading, to avoid a freeze when something first appears.
6. Look for page elements redrawn every frame, and for blur effects over the canvas.

## Check every change

1. Run the game and read the console.
2. Take the fixed-camera screenshots, and look at them.
3. Run the rule tests, and the self-play mode with real controls.
4. Report what you checked and what you could not. Frame rates measured without a graphics card mean nothing.
5. Ask the user to judge feel, pacing and sound. You cannot.

## Before publishing

- Check asset paths work from a subfolder, and test the live address.
- List every asset with its source, tool and licence. Flag any free plan or model that limits commercial use.
- Do not publish, or change a public page, until the user says so.

## Sources

- Structure and test hooks: [#56](https://www.reddit.com/r/threejs/comments/1xvq8rk/i_shipped_a_3v3_tactical_shooter_to_iphone_and/) [#58](https://www.youtube.com/watch?v=oYoi67-O1B8) [#65](https://www.youtube.com/watch?v=SRJIccNbnh0) [#70](https://github.com/majidmanzarpour/threejs-game-skills) [#73](https://github.com/StarKnightt/world-taste)
- Choosing how to make assets, and Blender scripts: [#6](https://www.reddit.com/r/aigamedev/comments/1ygyo3u/over_the_edge_i_think_ive_reached_the_most/) [#38](https://www.reddit.com/r/aigamedev/comments/1yh3ka1/imageto3d_vs_blender_mcp_which_is_actually_better/) [#46](https://www.reddit.com/r/ClaudeCode/comments/1xd2pam/what_are_your_tips_for_creating_assets_via/) [#61](https://www.youtube.com/watch?v=i-2NlEHaGjI) [#88](https://www.reddit.com/r/threejs/comments/1wqbiru/i_made_a_game_using_claude_whole_game_sonnet_5/)
- Generated models: [#9](https://www.youtube.com/watch?v=mbBNQXuJ6_I) [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk) [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI) [#36](https://www.youtube.com/watch?v=3VwOOwgId50) [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/) [#179](https://www.reddit.com/r/Tripo_ai/comments/1xvu0g5/how_to_get_good_topology_from_tripo/) [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/) [#205](https://www.reddit.com/r/Tripo_ai/comments/1vo3bdk/trying_codex_and_tripo_ai_for_animestyle_3d/)
- Export and compression: [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI) [#77](https://gltf-transform.dev/cli) [#78](https://github.com/donmccurdy/glTF-Transform)
- Sprites and tiles: [#26](https://www.youtube.com/watch?v=BMd6t9S2vDw) [#34](https://www.reddit.com/r/aigamedev/comments/1xry4oc/could_you_recommend_the_best_ai_for_generating/) [#63](https://www.youtube.com/watch?v=fVYXAHkuVQ4) [#82](https://community.openai.com/t/developing-sprite-sheets-with-gpt-image-2/1379831) [#83](https://dev.to/alanwest/how-to-stop-getting-garbage-sprite-sheets-from-ai-image-generators-3pli) [#86](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) [#144](https://www.reddit.com/r/aigamedev/comments/1u363gx/what_is_the_best_method_to_generate_the_most/) [#203](https://www.reddit.com/r/aigamedev/comments/1ygrjqd/my_ai_sprite_pipeline_notes_2d_prerendered_25d_3d/)
- Animation: [#59](https://www.reddit.com/r/Tripo_ai/comments/1sto0d8/question_about_rig_and_animation/) [#62](https://www.youtube.com/watch?v=g-cu5h0UH6M) [#73](https://github.com/StarKnightt/world-taste) [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/)
- Look and feel: [#1](https://www.reddit.com/r/TopologyAI/comments/1y97aoz/claude_sonnet_built_an_endless_steam_train_ride/) [#70](https://github.com/majidmanzarpour/threejs-game-skills) [#72](https://github.com/achimala/dream-loop) [#73](https://github.com/StarKnightt/world-taste)
- Performance: [#2](https://www.youtube.com/watch?v=dc5iJVInpPY) [#40](https://www.reddit.com/r/threejs/comments/1x0yqin/i_made_an_app_that_runs_threejs_games_on_100/) [#47](https://www.reddit.com/r/threejs/comments/1yk7ul7/coping_with_mobile_performance/) [#50](https://www.reddit.com/r/threejs/comments/1yela6a/i_shipped_a_3d_mobile_game_built_with_react/) [#55](https://www.reddit.com/r/threejs/comments/1x97ipo/aibuilt_threejs_scenes_often_look_great_on/) [#69](https://www.youtube.com/watch?v=NGMXRNxV9Yo) [#88](https://www.reddit.com/r/threejs/comments/1wqbiru/i_made_a_game_using_claude_whole_game_sonnet_5/)
- Checking and publishing: [#68](https://www.youtube.com/watch?v=urtH2VynIfA) [#80](https://www.tripo3d.ai/product-doc/getting-started/pricing-credits) [#89](https://www.youtube.com/watch?v=Blu9ZDyThY4) [#90](https://www.youtube.com/watch?v=gDRixKiXOI4) [#91](https://playwright.dev/docs/test-snapshots) [#215](https://www.reddit.com/r/ClaudeGameDev/comments/1xvpqng/72hour_game_jam_with_claude_code_blender_threejs/)
