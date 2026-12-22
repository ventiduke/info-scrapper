---
name: web-game-setup
description: Starts a browser game and gets it playable with plain shapes, using a tested Three.js, TypeScript and Vite starter (or Phaser for 2D). Use when the user wants to start a new web game or prototype, add test switches or tuning controls to an existing one, or restructure a browser game so it can be tested. Not for Unity, Godot or Unreal, and not for ordinary websites.
---

# Web game setup

The user is the designer. You build, run it, look at it, and report. Art comes later: this skill ends with a grey-box game that is worth playing.

If the folder already holds a game, do "An existing game" below. Otherwise go to section 1.

## An existing game

Do not copy the starter in, and do not add a bundler, TypeScript or a new structure the game does not need.

**Review first, changing nothing.**

1. Read the README, any design, decision or handoff notes, and the recent history. Follow the project's own rules. Note where the final game is meant to run: if the browser version is a prototype for Unity or another engine, say so early, because it decides how much web art is worth making.
2. Run the tests. Serve the game the way the project does, open it, and look at each main screen.
3. Find out: which framework and version, whether there is a build step, whether rules are separate from drawing, where randomness comes from, what test switches exist, and what is placeholder art.
4. Report on one page: what works, what is placeholder, what the art tools need, which one asset to make first, and questions only the user can answer. Then stop and wait for a yes.

**Then prepare it,** on a new branch, without changing rules or numbers. Add only what is missing, in the style of the project:

- The test switches from section 4, and `window.__game` with `{ ready, state, draws, triangles }`. Reuse switches the game already has. `web-game-check` works without them, but uses only one camera and cannot let the game play itself.
- A way to load GLB files that keeps the placeholder shape when a model is missing. `template/src/assets.ts` shows how. Without a build step, copy the loader files from the same Three.js release into the folder where the project keeps Three.js, and compress with Meshopt, which needs one small decoder file.
- A test room for one model, like `template/viewer.html`.
- `ASSETS.md`, and an `art/` folder for originals.

Take the same pictures before and after, and run the tests again.

Choose a first asset that appears often and does not need a skeleton. Mixamo only handles people-shaped characters, so animals and creatures should move through code or a simple Blender rig. If the game tints things to show their type, keep the model's colours pale or neutral so the tint still reads.

## 1. Agree on one page

Before any code, get answers to these. Ask only what the user has not said, all at once, and suggest a default for each.

- **Core action:** what the player does every few seconds.
- **Camera:** follow, top-down, side-on or first person.
- **Device:** phone, computer or both. This sets every budget later.
- **Look:** two or three words, plus any picture the user likes.
- **Not in this version:** at least three things.

Write the answers to `DESIGN.md` in the game's folder. Warn early if the idea depends on climbing, grabbing, close combat, or cloth such as capes. Those are where generated 3D breaks down first.

## 2. Choose the framework

- **3D or 2.5D:** Three.js, from the starter below.
- **Flat 2D:** Phaser 4. Have the user run `npm create @phaserjs/game@latest my-game`, because it asks questions (Web Bundler, then Vite). Its makers publish skills that prevent old Phaser 3 code: `claude plugin marketplace add phaserjs/skills`, then `claude plugin install phaser@phaserjs`. Keep rules 1 to 4 of section 4.
- **The project already uses something:** stay with it.

## 3. Copy the starter

Copy everything inside `${CLAUDE_SKILL_DIR}/template/`, including `.gitignore`, into the new game's folder. A repository cloned from GitHub may already hold a README, a licence and a `.gitignore`: keep them, and add the starter's lines to the `.gitignore`. Never copy over existing files. Then:

```
npm install
npm test
npm run dev
```

It is a small working game: collect the orbs with the arrow keys, WASD, the mouse or a finger. Check that it runs before changing it.

| File | Job |
|---|---|
| `src/sim.ts` | The rules, the `TUNING` numbers, and the self-playing bot. No Three.js in here |
| `src/main.ts` | Drawing and input |
| `src/assets.ts` | Loads GLB files, including Draco, Meshopt and KTX2 ones |
| `src/options.ts` | Test switches in the address |
| `viewer.html` | A test room for one model |
| `tests/sim.test.ts` | Plays 500 layouts without a browser |
| `ASSETS.md` | Where every asset came from |

If the folder is not a repository yet, offer to make it one. Commit the untouched starter first, if the user agrees.

## 4. Replace the example with the user's game

Work in steps that each leave something playable. Commit after each if the user wants commits.

1. **Rules go in `sim.ts`,** at a fixed 60 steps a second, and never import the renderer.
2. **Randomness comes from `createRng(seed)`,** never `Math.random()` or the clock. Then any problem can be replayed.
3. **Every number that affects feel goes in `TUNING`.**
4. **Keep the test switches working:** `?cam`, `?hud=0`, `?seed`, `?auto`, `?freeze` and `window.__game`. The `web-game-check` skill depends on them. Rename the fixed cameras to suit the game.
5. **Update `autopilot`** so the bot plays through the same input as a person, and can win.
6. **Rewrite the tests** for the new rules. Keep "every layout can be finished".
7. **Plain boxes only.** Give each kind of object one flat colour and its true size in metres.

Add physics only if the game needs stacking, slopes or tumbling. Then use `@dimforge/rapier3d-compat` and call `await RAPIER.init()` first.

## 5. Tune with the user

You cannot feel the controls. Offer sliders for the five numbers that matter most, using `lil-gui` as a development package shown only with `?tune`. Ask the user to play and tell you which way each should go. Copy the numbers they settle on into `TUNING`.

## Done when

- `npm test` and `npm run build` pass, and you have looked at the running game.
- The bot can finish it.
- The user has played it and says it is worth adding art to. If it is not fun with boxes, change the rules, not the look.

Next: `web-3d-assets` or `web-2d-assets`, then `web-game-look`.
