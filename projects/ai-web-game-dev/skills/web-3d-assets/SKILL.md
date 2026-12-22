---
name: web-3d-assets
description: Takes 3D assets from idea to a small, correct GLB in a browser game, using Gemini pictures, Tripo, Mixamo and Blender. Writes the prompts for the user to paste, then repairs, rigs, animates, compresses and checks the files. Use when the user wants a character, creature, prop or set of props for a Three.js game, has a model that is too big, floating, the wrong size or too heavy, or wants Mixamo animations in one file. Not for sprites, and not for Unity or Unreal imports.
---

# 3D assets for the web

The user pastes prompts into Gemini, Tripo and Mixamo by hand. You write the prompts, wait for files, and do everything in between. Never use an API or spend credits for them unless they ask.

## Handing work over

When a step needs the user, stop and give one card, then wait:

> **Your turn: [tool]**
> 1. What to open and choose.
> 2. The prompt, in a code block, ready to paste.
> 3. What a good result looks like, and what to reject.
> 4. **Save it as** `art/…/name.ext` and tell me.

One tool per card. When the file arrives, look at it before going on. Say plainly if it should be made again, because a bad picture never becomes a good model.

| Folder | Holds |
|---|---|
| `art/reference/` | Pictures from Gemini |
| `art/tripo/` | Models as downloaded. Never edit these |
| `art/blender/` | Your Blender scripts, and uncompressed models |
| `art/mixamo/` | Mixamo files. Not in a public repository |
| `public/models/` | Finished files the game loads. Create it if it is missing. In a game without a build step, use the folder it already keeps such files in, or `assets/models/`, here and below |

Add a line to `ASSETS.md` for each finished asset: tool, plan or licence, prompt, date.

## Choose the route first

| Asset | Route |
|---|---|
| Crates, walls, vehicles, machines, modular kits | Write a Blender Python script |
| Several small props in one style | Gemini "showroom" picture → Tripo → `split` |
| People, creatures, complicated props | Gemini → Tripo → Blender, plus Mixamo for people |
| Common objects | A free library: Kenney, Quaternius, Poly Haven. Note the licence |

If the user has not already said, agree on the list and a triangle budget for each before making any. A starting point: small prop 500, large prop 2,000, player character 5,000 to 10,000. Make one asset all the way to the game before starting a batch.

## The tool

`scripts/model.py` runs inside Blender without its window. On Windows, Blender is usually at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`; use the newest folder there. Call it like this, in one line:

```
"<blender>" -b --factory-startup --python-exit-code 1 --python "${CLAUDE_SKILL_DIR}/scripts/model.py" -- check art/tripo/hero.glb
```

**Keep `--python-exit-code 1` before `--python`.** After it, a crashed script still reports success.

| Command | Does |
|---|---|
| `check MODEL [--max-triangles N]` | Reports size, origin, triangles, textures, bones, clips and problems. With a limit, any problem gives exit code 1 |
| `views MODEL FOLDER [--clip NAME]` | Pictures from four sides and at an angle. Look at them |
| `prep MODEL OUT.glb --height 1.78 [--triangles 6000] [--texture 1024] [--turn 90]` | Reduces, scales, centres, and puts the feet on the floor |
| `split MODEL FOLDER [--gap 0.1]` | One file per prop, from a sheet of props |
| `mixamo-out MODEL OUT.fbx --height 1.78` | The plain shape to upload to Mixamo |
| `mixamo-in CHARACTER.fbx OUT.glb --clips FOLDER --materials PREPARED.glb` | One GLB with the skeleton, every clip and the real textures |

It never writes over its input.

## Making it with a script

For walls, crates, vehicles and machines. Save the script as `art/blender/[name].py`, and run it with the same options as above.

- One unit is one metre. The front faces -Y in Blender. The origin is at the centre of the base, or at the hinge for a part that turns.
- Give each part that will move its own named object. Join the rest.
- Use plain Principled materials with flat colours or image textures. Procedural Blender textures export as white unless baked.
- Lower the default detail of round shapes: 12 segments and 6 rings are enough for a small sphere.
- Apply scale and modifiers, then export with `bpy.ops.export_scene.gltf(filepath=…, export_format="GLB", export_yup=True)`.
- Finish with `check --max-triangles` and `views`. Then go to "Compress a copy".

## Characters

1. **Picture.** Give the user the character prompt from `references/prompts.md`, filled in. Check the result: whole body, arms clear of the body, fingers apart, feet apart, plain background, nothing held.
2. **Model.** Give the Tripo card from `references/tripo-and-mixamo.md`.
3. **Check.** Run `check` and `views`. Reject fused fingers, arms joined to the body, or a missing back. Ask for another try instead of repairing those.
4. **Prepare.** Run `prep` with the real height and triangle budget. If `views` shows the back when you asked for the front, add `--turn 180`. Look again: reduction can spoil faces and hands.
5. **Rig.** Run `mixamo-out`, then give the Mixamo card. The first download is the character **with skin**, and each animation after it **without skin**.
6. **Combine.** Put the character in `art/mixamo/` and the animations in `art/mixamo/clips/`, named for what they are, because the file names become the clip names. Run `mixamo-in`.
7. **Look at the joints.** Use `views --clip` for each clip. Then look closely at shoulders, elbows, hips and wrists in the test room, where the whole body is too small to judge.

If two attempts at rigging fail, change the model: simpler clothes, wider pose, fewer loose parts.

## Props

1. Give the showroom prompt: every prop on one plain floor, with clear gaps.
2. One Tripo model for the whole sheet, then `split`. Do not use Blender's "separate by loose parts", which breaks generated models into thousands of pieces.
3. If two props come out as one, lower `--gap`. If one prop comes out in pieces, raise it.
4. Run `prep` on each with its real height.

## Compress a copy

Install once in the game: `npm install --save-dev @gltf-transform/cli`. Look first, then shrink:

```
npx gltf-transform inspect art/blender/hero.glb
npx gltf-transform optimize art/blender/hero.glb public/models/hero.glb --compress meshopt --texture-compress webp --texture-size 1024 --flatten false --join false --palette false --instance false --simplify false --prune false
```

Those `false` switches matter. By default the tool merges named parts and deletes empty markers, so doors, wheels and weapon sockets disappear. For scenery with no named parts, leave them out and it will do more.

- The folder `public/models` must exist first, or the command fails.
- **Meshopt** suits characters and scenery, because it also shrinks animation. But it changes the position and scale of every part.
- **Draco** leaves those alone. Use `--compress draco` for a model with parts the game moves itself, such as a door or a wheel, or they will turn around the wrong point.
- **KTX2** textures use less graphics memory, but need the separate KTX-Software program. Try them only if memory is the measured problem.
- Aim for under 1 MB for a character and under 8 MB for everything on the first screen.

## Load and compare

The `web-game-setup` starter already loads all of these. In another project, copy its `src/assets.ts`. `KTX2Loader` needs `detectSupport(renderer)`, and characters must be copied with `SkeletonUtils.clone`.

Copy the uncompressed file to `public/models/hero-original.glb` for this step, and delete that copy afterwards, because everything in `public/` is published. Open the test room with both versions side by side, and look at each clip:

```
http://localhost:5173/viewer.html?model=models/hero.glb&compare=models/hero-original.glb&clip=walking
```

Add `&view=front`, `side` or `back` for a fixed view. Colours differ a little between Blender's pictures, the test room and the game, so judge them in the game. Check that `front` faces the camera, the height is right, the floor is 0, and nothing flickers. Then put it in the game.

## In the game

- Fade between clips with `crossFadeTo` over about 0.2 seconds.
- Match speed to the feet: movement speed is stride length times steps per second. Watch at quarter speed for sliding.
- Attach held items to the hand bone.
- Use `InstancedMesh` for repeated props.

## Done when

The asset is in the game at the right size, within its budget, seen from every side and in every clip, listed in `ASSETS.md`, and approved by the user.
