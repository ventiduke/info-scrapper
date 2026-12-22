---
name: web-2d-assets
description: Makes consistent 2D art for browser games, including character animation sheets, tiles and backgrounds, from pictures the user makes in Gemini or from a 3D model. Writes the prompts to paste, then removes backgrounds, matches scale, lines up feet, builds sheets and tests tiles. Use when the user wants sprites, a walk cycle, a tileset or pixel art, or when existing frames jitter, pulse, change colour or show seams. Not for 3D models or website images.
---

# 2D assets for the web

The user makes pictures in Gemini by hand. You write each prompt, wait for the file, and do the cleaning. When a step needs the user, stop and give one card: what to open, the prompt in a code block, what to reject, and **Save it as** `art/…`. Look at every picture that arrives before using it.

## Choose the route first

| Need | Route |
|---|---|
| A character seen from several directions, or with many animations | **From a 3D model.** The only route here that cannot drift |
| A side-view character with one or two short animations | From Gemini pictures |
| Tiles and backgrounds | From Gemini pictures |
| Effects such as sparks, smoke and hits | Draw them in code |

Fix these before any picture is made, and write them in `ART.md`: camera angle, height of the character in pixels, frames for each animation, palette as hex codes, outline or none, light direction.

Both scripts need a one-time set-up. `sprites.py` needs Python with `python -m pip install pillow numpy`. `render_frames.py` needs Blender 5.

## Route 1: from a 3D model

Use the `web-3d-assets` skill to get an animated GLB, then:

```
"<blender>" -b --factory-startup --python-exit-code 1 --python "${CLAUDE_SKILL_DIR}/scripts/render_frames.py" -- hero.glb art/sprites/hero --clip walk --directions 8 --frames 8 --height 128 --tilt 30
```

Keep `--python-exit-code 1` before `--python`, or a crash looks like success. The result is one sheet with a row for each direction, plus a data file. If it reports `"cut_off": true`, part of the character left the picture.

- Use `--tilt 0` for a side view and about 30 for a raised view.
- Eight frames can look choppy. Try 12 or 16 for a character that is always on screen.
- For pixel art, put the frames through `sprites.py cut <out>/frames … --pixel`, one direction at a time.

## Route 2: from Gemini

Do not ask for a finished animation in one go. Work in this order, using `references/prompts.md`:

1. **One approved picture** of the character: side view, neutral pose, flat magenta background.
2. **Key poses,** one picture each, always attaching the approved picture. A walk needs four: contact, passing, opposite contact, opposite passing.
3. **Play those four in the game.** If they do not match, make the odd one again. Do not add frames to hide it.
4. **Frames in between,** only if the four work.

Then clean up:

```
python "${CLAUDE_SKILL_DIR}/scripts/sprites.py" cut art/reference/hero-walk public/sprites --name hero-walk --height 128 --fps 8
```

It takes a folder of separate pictures, or one sheet with `--grid 4x2`. Pictures are used in order of file name.

| Switch | Use it when |
|---|---|
| `--pixel --colours 24` | The game is pixel art. Hard edges and one palette for all frames |
| `--tolerance 60` | Parts of the character disappear. Raise it instead if background is left over |
| `--edges-only` | The character contains the background colour |
| `--jumps` | Frames leave the ground, so their height must be kept |
| `--trim 2` | A coloured outline is left around the character |

Read the `notes` in its answer, and look at the preview GIF. It gives every frame one scale and lines up feet and upper body. Never scale or centre frames one by one: that is what makes characters pulse and slide.

Heights that vary by more than 15% usually mean the pictures do not match. Go back to step 2.

## Tiles

1. Ask for one tile at a time, using an approved tile as the reference for the next.
2. Test it repeated three by three:

```
python "${CLAUDE_SKILL_DIR}/scripts/sprites.py" tile grass.png grass-3x3.png
```

3. Look at the result even if the number is good. A bright pebble that repeats shows as a grid.
4. Arrange levels by hand or by rules. Picture models are poor at laying out a level that plays well.

## Put it in the game

The data file gives the frame size, count, speed and anchor.

- **Phaser 4:** `this.load.spritesheet(key, png, { frameWidth, frameHeight })`, then `generateFrameNumbers`. Set the sprite's origin to the `origin` values. For pixel art, set `pixelArt: true` in the game's configuration.
- **Three.js:** use the sheet as a texture and move `texture.offset`. For pixel art, set `magFilter` and `minFilter` to `NearestFilter`, turn off `generateMipmaps`, and scale by whole numbers.
- A sheet over 4,096 pixels on a side can fail on older phones. Split it.

## Done when

The animation loops in the running game without jitter, colour changes or leftover background, `ASSETS.md` lists it, and the user approves it at the size players will see.
