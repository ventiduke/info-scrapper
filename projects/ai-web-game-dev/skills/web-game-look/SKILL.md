---
name: web-game-look
description: Improves how a Three.js or Phaser game looks and feels, by working towards one target picture with fixed-camera screenshots, a separate critic and one change at a time. Covers lighting, colour, materials, atmosphere, effects, movement and feedback. Use when a browser game works but looks flat, plain or generic, when the user has a reference picture to match, or when hits and jumps feel weak. Not for fixing errors or slow frames; use web-game-check for those.
---

# Look and feel

Start only when the game is fun with plain shapes. Keep it playable the whole time.

## 1. Get a target

Take a screenshot of the game from its main camera with `?cam=hero&hud=0&freeze=300`. Then stop and give the user this card:

> **Your turn: Gemini**
> 1. Start a new chat and attach `shots/hero.png`, plus one or two photos or games you like.
> 2. Paste the prompt below.
> 3. Pick the one you would want to play. Reject any that move the camera or add things the game does not have.
> 4. **Save it as** `art/reference/target.png` and tell me.

```
Image 1 is a screenshot of my game with placeholder shapes. Repaint it as a real in-engine screenshot of the finished game, running in a web browser. Keep the same camera, layout, and position and size of every object.
Style: [style]. Time and weather: [for example "late afternoon, light haze"]. Palette: [hex colours]. Images 2 and 3 are for mood and light only.
It must be achievable in real time: simple shapes, a few good materials, one main light. Not concept art, no painted brush strokes, no text, no interface.
```

Look at the picture yourself. Write five to eight things to match in `LOOK.md`, such as "warm low sun from the left", "ground darker than the sky", "far hills fade to blue". Agree on them with the user. This list is what you check against.

## 2. Work in this order

One system at a time. Finish it before the next.

1. **Light and colour:** direction and warmth of the sun, sky light, tone mapping, background, fog.
2. **Ground and large shapes**
3. **Materials**
4. **Props and plants:** vary size, turn and tint.
5. **Characters**
6. **Effects and movement**
7. **Post-processing,** last and optional. Glow does not rescue plain shapes.

### Three.js settings that change the most

- Outdoor light: one `DirectionalLight` with shadows plus a `HemisphereLight`. Indoor or metal: `scene.environment`, for example from `RoomEnvironment`. Metal looks black without it.
- Tone mapping is off by default. Try `ACESFilmicToneMapping`, `AgXToneMapping` and `NeutralToneMapping`, and take a picture of each.
- Match the fog colour to the horizon.
- Fit the shadow camera closely around the play area. That sharpens shadows more than a bigger map.
- Mark colour textures as `SRGBColorSpace`. Leave normal and roughness textures alone.
- Older tutorials mislead here: `PCFSoftShadowMap` is deprecated, `RGBELoader` is now `HDRLoader`, and release 188 removed `SSAOPass`, `GTAOPass`, `SAOPass` and `SSRPass`. Check the installed version before copying code.

## 3. The loop

1. Take the same fixed-camera pictures as before. Use the script from `web-game-check` if it is installed.
2. **Have a separate agent judge them.** Give it only the target, the pictures and `LOOK.md`, not your reasons. Ask for the three biggest differences, worst first, with where in the picture each one is. Builders are too kind to their own work.
3. Fix the worst one. Change one thing.
4. Compare the new picture with the last. If it is not better, undo it.
5. Check the cost: frame time and draw calls must stay within budget.

Stop after about five rounds and show the user before and after. If two rounds in a row bring no clear gain, change the approach, or ask whether the target is right.

## 4. Feel

For each thing the player does, ask: what moves, what is heard, and how soon? Aim for a visible answer in the next frame.

- **Movement:** short acceleration, faster falling than rising, and a little forgiveness: accept a jump pressed just before landing or just after leaving a ledge.
- **Hits:** a pause of 50 to 80 milliseconds, a flash, a small push, particles. Use camera shake sparingly, with a switch to turn it off.
- **Easing:** nothing important should start or stop at a constant speed.
- **Rules stay in the rules.** Shake, flashes and particles belong to the drawing code and must not change the game state.

Put the numbers in `TUNING` and let the user adjust them. You can check that feedback happens. You cannot judge whether it feels good, and you cannot hear, so ask.

### Effects

Draw them in code. Make three different drafts, show them together on one sheet of frames, let the user pick, and improve that one. Pool particles instead of creating them during play, and draw them with instancing.

## Done when

Every line of `LOOK.md` is met or dropped by agreement, the frame time is within budget, and the user prefers the new version.
