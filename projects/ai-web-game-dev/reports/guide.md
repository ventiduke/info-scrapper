This guide follows the order you would work in. It assumes Claude Code, Three.js for 3D and Blender for asset repair. The 2D route is in step 6.

## 1. Decide the shape of the game

Write one page before any code: the core action, the camera, the art style, the target device and what is out of scope.

- **Scope to what the agent does well.** A 72-hour jam team chose a walking game in one indoor space because they knew Claude's limits and could finish the lighting [#215](https://www.reddit.com/r/ClaudeGameDev/comments/1xvpqng/72hour_game_jam_with_claude_code_blender_threejs/).
- **Limit the asset list.** One beginner project capped it at 19 before building anything [#89](https://www.youtube.com/watch?v=Blu9ZDyThY4).
- **Avoid at first:** climbing, grabbing, close combat and capes. Motion and hand contact are where AI-built 3D breaks [#73](https://github.com/StarKnightt/world-taste), and one tutorial removed the hero's cape to avoid cloth simulation [#76](https://www.youtube.com/watch?v=dzDgLvjT3zY).
- **Collect real reference photos.** They improved realism more than extra prompting in one project [#68](https://www.youtube.com/watch?v=urtH2VynIfA). Aim for two or three per camera view [#73](https://github.com/StarKnightt/world-taste).

**Pick the framework:** Three.js for 3D. For 2D, use Phaser unless you have a reason not to [#20](https://www.youtube.com/watch?v=fv4KhkjMr34).

## 2. Set up the project

1. **Start with Vite and TypeScript**, and add Rapier only if you need real physics [#68](https://www.youtube.com/watch?v=urtH2VynIfA) [#70](https://github.com/majidmanzarpour/threejs-game-skills).
2. **Keep game rules apart from drawing.** Run the rules at a fixed 60 steps a second, in files that never import Three.js or Phaser. Tests can then run without a browser [#56](https://www.reddit.com/r/threejs/comments/1xvq8rk/i_shipped_a_3v3_tactical_shooter_to_iphone_and/) [#65](https://www.youtube.com/watch?v=SRJIccNbnh0).
3. **Use seeded randomness**, so a problem can be replayed exactly [#70](https://github.com/majidmanzarpour/threejs-game-skills) [#71](https://github.com/majidmanzarpour/threejs-procedural-dungeon).
4. **Add test hooks from day one:** fixed cameras such as `?cam=hero`, a way to hide the interface such as `?hud=0` [#73](https://github.com/StarKnightt/world-taste), and a self-play mode such as `?auto` [#58](https://www.youtube.com/watch?v=oYoi67-O1B8).
5. **Use version control**, and commit each working step [#148](https://www.reddit.com/r/aigamedev/comments/1xfw7ba/tips_for_anyone_using_ai_to_make_games_things_i/).

Build a grey-box version you can play before adding art. The larger Three.js skill set orders the work the same way: playable loop, one representative scene, then expand [#70](https://github.com/majidmanzarpour/threejs-game-skills).

## 3. Choose how to make each 3D asset

| Asset | Start with |
|---|---|
| Effects, blocks, simple scenery | Three.js code |
| Walls, vehicles, machines, modular kits | Agent-written Blender scripts [#38](https://www.reddit.com/r/aigamedev/comments/1yh3ka1/imageto3d_vs_blender_mcp_which_is_actually_better/) [#61](https://www.youtube.com/watch?v=i-2NlEHaGjI) |
| Characters, creatures, complicated props | Image to 3D, then Blender [#38](https://www.reddit.com/r/aigamedev/comments/1yh3ka1/imageto3d_vs_blender_mcp_which_is_actually_better/) |
| Common objects | A free library: Kenney, Quaternius, Poly Haven, ambientCG [#73](https://github.com/StarKnightt/world-taste) |

### Connect Blender

The official connector is in Claude Desktop under **Customize → Connectors → Blender** [#4](https://www.youtube.com/watch?v=hnpNRoKdneo).

1. Install it there, then get the add-on from Blender's site by dragging its link into Blender. The video's maker had to drag it three times: to allow online access, add the repository and install.
2. Check **Preferences → Add-ons → MCP** says the server is running.
3. Name Blender in your prompt, so Claude uses it.

The bridge lets the agent run any Python in Blender without a password. Keep it on your own computer, save your file first, and turn it off when you finish [#61](https://www.youtube.com/watch?v=i-2NlEHaGjI).

The popular community add-on `mcp-for-blender` [#113](https://github.com/ahujasid/mcp-for-blender) carries a safety warning in this collection: its instructions include running a script straight from the internet. Look through any repository before installing it.

### Build in Blender by script

For repeatable parts, have the agent write a script and run Blender without its window [#61](https://www.youtube.com/watch?v=i-2NlEHaGjI):

```
blender -b --factory-startup --python-exit-code 1 --python make_part.py
```

Keep `--python-exit-code 1` before `--python`. Without it, or with it at the end, a crashed script still reports success (tested on Blender 5.3.1). Ask for these rules:

- One unit is one metre, with the origin at the centre of the base.
- Apply rotation and scale, then export with +Y up.
- State a triangle budget. The course used 500 for a simple prop.
- Lower the default detail: a sphere drops from 960 triangles to 120 at 12 segments and 6 rings.
- Finish with a script that checks size, scale, up axis and floor contact. Read that script once, because one check passed wrongly.

## 4. Take a character or prop from image to GLB

This combines the most complete chain in the collection [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/) with the steps where others went into more detail.

**1. Make the reference image.**
- **Props:** ask for a "showroom floor", with every prop spaced apart on a plain neutral floor, soft light from above and faint shadows. One image gave 39 usable props [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
- **Characters:** ask for a wide A-pose, arms 40 degrees from the body, fingers spread, feet apart [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/). Spread wings and limbs, or they fuse [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/).
- Keep fine patterns for textures, not shape [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/).

**2. Generate in Tripo.**
- Use several views for main characters, in the order front, left, back, right. Front is required [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/). They must match each other and be in the right order [#186](https://www.reddit.com/r/Tripo_ai/comments/1ufuo74/single_image_vs_multiview_in_tripo_where_each_one/).
- Use the low-polygon mode, called Smart Mesh or Smart Low Poly. The HD mode is too dense to use directly [#179](https://www.reddit.com/r/Tripo_ai/comments/1xvu0g5/how_to_get_good_topology_from_tripo/) [#193](https://www.reddit.com/r/Tripo_ai/comments/1xyivbh/is_tripo_ai_worth_paying_for_as_a_game_developer/).
- To reduce an existing model: **Retopology → Smart Low Poly on → Quad or Triangle → Polycount**, one part at a time [#36](https://www.youtube.com/watch?v=3VwOOwgId50). Treat the count as a request: one person asked for 3,000 and got 5,180 [#36](https://www.youtube.com/watch?v=3VwOOwgId50).
- For a detailed character, make the parts separately so one bad part can be redone [#9](https://www.youtube.com/watch?v=mbBNQXuJ6_I) [#179](https://www.reddit.com/r/Tripo_ai/comments/1xvu0g5/how_to_get_good_topology_from_tripo/).

**3. Split a prop sheet with Python, not Blender's "separate by loose parts".** Blender produced 21,409 fragments. The working method groups faces by their position on the floor [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).

**4. Rig.**
- Ask Tripo's rig check first. It is free [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/) [#70](https://github.com/majidmanzarpour/threejs-game-skills). If it says no, generate again rather than forcing it [#70](https://github.com/majidmanzarpour/threejs-game-skills).
- For humanoids, send Mixamo an FBX with geometry only, about 1.78 m tall, then put the materials back [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).

**5. Repair in Blender.** Fix the scale, put the feet at zero, check joints. If you simplified the model, realign it first, because the tools reset its position [#9](https://www.youtube.com/watch?v=mbBNQXuJ6_I) [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk).

**6. Bake detail onto the simple model.** Do this if you made a dense version as well.
- One creator had Claude bake colour and normals through Blender in about two and a half minutes [#9](https://www.youtube.com/watch?v=mbBNQXuJ6_I).
- By hand with the paid SimpleBake add-on: both models at the same position, 2K textures, Bake to Target, cage about 0.06. Make a new cage after any edit, or the bake turns black [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI).
- Procedural Blender materials export as white, so they always need baking [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI).

**7. Export.** Choose `.glb`, limit it to visible objects, and use WebP textures [#23](https://www.youtube.com/watch?v=fBH8SYA1aTI). Keep the material to a plain Principled BSDF. Touching Transmission or Coat switches Three.js to a slower material [#17](https://www.youtube.com/watch?v=j0j2Y84CyuA).

**8. Compress, in a copy.** Look before you optimise [#77](https://gltf-transform.dev/cli) [#78](https://github.com/donmccurdy/glTF-Transform):

```
gltf-transform inspect hero.glb
gltf-transform optimize hero.glb hero-web.glb --compress draco --texture-compress webp
```

- The tool's own documentation warns that the defaults may not suit every scene.
- For animated characters, look at `gltf-transform meshopt`. Meshopt also covers animation data, while Draco covers geometry only [#78](https://github.com/donmccurdy/glTF-Transform).
- The chain's target was under 8 MB per model with 1K textures [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).

**9. Load it and look.** Print the scene's parts to the console first, so you know what can be moved separately [#79](https://threejs.org/manual/pages/load-gltf.html). Then test in a small walkable room before it goes in the game [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).

**Decoders:** a Draco, Meshopt or KTX2 file needs a matching decoder in Three.js, and no source here shows that set-up. The [web-3d-assets skill](https://ventiduke.github.io/info-scrapper/#/p/ai-web-game-dev/skills/web-3d-assets) and the starter project now include one. It was tested with all three on Three.js 0.188. Keep an uncompressed copy to compare.

**Check joints up close.** A whole-body picture gives a shoulder about 60 pixels. Ask for each joint from the front and at an angle [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).

## 5. Animate

1. **Rig in Mixamo from the start where you can.** Combining a Tripo rig with Mixamo clips cost one person two days, with wrong height and direction [#59](https://www.reddit.com/r/Tripo_ai/comments/1sto0d8/question_about_rig_and_animation/).
2. **Reuse one set of clips.** They attach by bone name, so one library can serve every character with that skeleton [#175](https://www.reddit.com/r/ClaudeGameDev/comments/1vpmcur/we_run_this_exact_chain_for_3d_browser_games/).
3. **If you must retarget,** Auto-Rig Pro's Remap (paid) goes: Auto Scale, Build Bones List, choose a preset, mark the root, Re-Target. Expect to fix arms, wrists, fingers and feet afterwards [#62](https://www.youtube.com/watch?v=g-cu5h0UH6M).
4. **Match speed to the feet.** Movement speed is stride length times steps per second. Check it at quarter speed [#73](https://github.com/StarKnightt/world-taste).
5. **Attach weapons to the hand bone** with full weight, after rigging the body without them [#11](https://www.youtube.com/watch?v=WcJBCMwj6yk).

## 6. Make 2D characters, tiles and effects

**Characters with many directions: go through 3D.** Make one image, turn it into a model, animate it, and render each frame from a fixed orthographic camera [#26](https://www.youtube.com/watch?v=BMd6t9S2vDw) [#144](https://www.reddit.com/r/aigamedev/comments/1u363gx/what_is_the_best_method_to_generate_the_most/). SpriteCast [#97](https://github.com/Sunghwan0112/spritecast) automates a version of this and can redraw the frames in your style. Its own maker says eight frames look choppy and 16 work better [#155](https://www.reddit.com/r/aigamedev/comments/1y8jq52/drawing_game_sprites_over_a_plain_3d_mannequin/).

**Side-view characters: work from one approved image.**
1. Fix the canvas size, camera, palette and frame count first [#86](https://github.com/gamedev-skills/awesome-gamedev-agent-skills).
2. Get one pose right, then make the key poses, then the frames between [#203](https://www.reddit.com/r/aigamedev/comments/1ygrjqd/my_ai_sprite_pipeline_notes_2d_prerendered_25d_3d/).
3. Use a flat magenta background, not "transparent" [#34](https://www.reddit.com/r/aigamedev/comments/1xry4oc/could_you_recommend_the_best_ai_for_generating/).
4. For copying a pose, tell the model not to mirror it, and that left and right are the character's own [#82](https://community.openai.com/t/developing-sprite-sheets-with-gpt-image-2/1379831).
5. Clean up in code: remove the background from the edges inward, use one scale for all frames, line the feet up, reduce with nearest-neighbour, apply one palette [#63](https://www.youtube.com/watch?v=fVYXAHkuVQ4) [#83](https://dev.to/alanwest/how-to-stop-getting-garbage-sprite-sheets-from-ai-image-generators-3pli) [#203](https://www.reddit.com/r/aigamedev/comments/1ygrjqd/my_ai_sprite_pipeline_notes_2d_prerendered_25d_3d/).
6. Play it in the game before making more [#34](https://www.reddit.com/r/aigamedev/comments/1xry4oc/could_you_recommend_the_best_ai_for_generating/).

Do not scale and centre each frame on its own. Most jitter comes from the anchor point [#203](https://www.reddit.com/r/aigamedev/comments/1ygrjqd/my_ai_sprite_pipeline_notes_2d_prerendered_25d_3d/).

**Tiles.** PixelLab connects to Claude and makes top-down, side-view and isometric tiles, among other things [#81](https://www.pixellab.ai/mcp). Reuse an approved tile as the reference for the next set [#28](https://www.youtube.com/watch?v=q9z2Vhpz-Z8), and check a tile repeated three by three [#86](https://github.com/gamedev-skills/awesome-gamedev-agent-skills). AI is weaker at arranging tiles into a good level [#146](https://www.reddit.com/r/aigamedev/comments/1wtjsoc/150_hours_into_game_dev_and_ive_become_extremely/).

**Effects.** Have the agent draw them in code, make three to five different drafts, and improve the best for at least three rounds using a contact sheet [#74](https://github.com/patch-gg/pixelfx). The pixelfx library has 244 ready effects, and its sheets work with Phaser's atlas loader [#74](https://github.com/patch-gg/pixelfx). It carries the same safety warning as above: read it before you install.

## 7. Get the look right

Work on one thing at a time: terrain, sky and light, water, plants, props, characters, then polish [#73](https://github.com/StarKnightt/world-taste).

1. Set fixed cameras, and take a screenshot from each.
2. Put them beside the reference photos.
3. Have a **separate** agent judge them, so the builder does not mark its own work [#1](https://www.reddit.com/r/TopologyAI/comments/1y97aoz/claude_sonnet_built_an_endless_steam_train_ride/) [#73](https://github.com/StarKnightt/world-taste).
4. Fix the worst problem, and repeat. Stop after about five rounds [#1](https://www.reddit.com/r/TopologyAI/comments/1y97aoz/claude_sonnet_built_an_endless_steam_train_ride/) [#73](https://github.com/StarKnightt/world-taste). If two rounds bring no real gain, change the approach [#72](https://github.com/achimala/dream-loop).

If you use a generated target picture, ask for a "real in-engine screenshot", not concept art [#72](https://github.com/achimala/dream-loop). Glow does not rescue plain shapes: fix form, materials and lighting first [#70](https://github.com/majidmanzarpour/threejs-game-skills).

## 8. Keep it fast

Do these in order:

1. **Cap the pixel ratio** at 2, or 1.5 on phones. One shipped Android game called this its biggest gain [#50](https://www.reddit.com/r/threejs/comments/1yela6a/i_shipped_a_3d_mobile_game_built_with_react/) [#55](https://www.reddit.com/r/threejs/comments/1x97ipo/aibuilt_threejs_scenes_often_look_great_on/).
2. **Cut draw calls.** Read `renderer.info.render.calls` [#55](https://www.reddit.com/r/threejs/comments/1x97ipo/aibuilt_threejs_scenes_often_look_great_on/). Merge static pieces that share a material, and use `InstancedMesh` for repeats. One demo went from 9 to 60 frames a second with 10,000 objects [#69](https://www.youtube.com/watch?v=NGMXRNxV9Yo).
3. **Do not merge a whole large map.** Split it into chunks, so parts out of view can be skipped [#2](https://www.youtube.com/watch?v=dc5iJVInpPY).
4. **Use one shadow light** with a 1024 map, and make post-processing optional [#55](https://www.reddit.com/r/threejs/comments/1x97ipo/aibuilt_threejs_scenes_often_look_great_on/).
5. **Prepare shaders while loading** with `renderer.compile()` [#40](https://www.reddit.com/r/threejs/comments/1x0yqin/i_made_an_app_that_runs_threejs_games_on_100/).
6. **Avoid `backdrop-filter` over the canvas.** It cost 25 to 64 ms a frame on a cheap phone [#50](https://www.reddit.com/r/threejs/comments/1yela6a/i_shipped_a_3d_mobile_game_built_with_react/).
7. **Test on a real phone early.** Browser tools do not show heat or throttling [#55](https://www.reddit.com/r/threejs/comments/1x97ipo/aibuilt_threejs_scenes_often_look_great_on/).

Two traps: `mergeGeometries` returns null if some pieces are indexed and some are not [#50](https://www.reddit.com/r/threejs/comments/1yela6a/i_shipped_a_3d_mobile_game_built_with_react/). And after moving instances, call `computeBoundingSphere()`, or they can vanish [#69](https://www.youtube.com/watch?v=NGMXRNxV9Yo).

## 9. Check and publish

1. **After every change:** run the game, read the console, take screenshots, look at them [#68](https://www.youtube.com/watch?v=urtH2VynIfA).
2. **Add a bot** that plays with the real controls. In one game it proved all 24 stars could be reached, after two could not [#89](https://www.youtube.com/watch?v=Blu9ZDyThY4).
3. **Test the rules** without a browser, in large numbers [#90](https://www.youtube.com/watch?v=gDRixKiXOI4).
4. **Play it yourself.** Bots do not judge pacing, controls or fairness [#215](https://www.reddit.com/r/ClaudeGameDev/comments/1xvpqng/72hour_game_jam_with_claude_code_blender_threejs/).
5. **Before release:** check that asset paths are relative [#89](https://www.youtube.com/watch?v=Blu9ZDyThY4), keep a list of each asset's source and licence [#86](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), and test the live address again.
6. **Let people play as guests.** One developer said this removed the main barrier [#5](https://www.reddit.com/r/aigamedev/comments/1xgcszc/9_days_ago_i_posted_the_game_i_built_with_opus_55/).

## Mistakes to avoid

- Buying a Tripo website plan for the agent to use. API credits are separate [#184](https://www.reddit.com/r/Tripo_ai/comments/1x9vq4w/tripo_ai_refused_a_refund_with_zero_usage/).
- One giant prompt for a whole game. Developers looking at one such example expected many of its systems to need rebuilding [#18](https://www.reddit.com/r/threejs/comments/1vebu74/build_with_threejs_and_claude_code_agentic_loops/).
- Spending the token allowance on models. One person's Blender workflow used a weekly Max limit in three days [#22](https://www.reddit.com/r/ClaudeCode/comments/1xc130o/i_think_im_most_impressed_by_the_claude_to/).
- Generating sound effects by default. Commenters suggested a bought library at about $50 [#6](https://www.reddit.com/r/aigamedev/comments/1ygyo3u/over_the_edge_i_think_ive_reached_the_most/).
