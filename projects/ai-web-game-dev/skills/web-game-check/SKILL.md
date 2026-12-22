---
name: web-game-check
description: Tests a browser game by opening it in Edge or Chrome, reading errors, taking fixed-camera pictures, letting it play itself and measuring frame time, then finds slow spots and prepares it for itch.io or GitHub Pages. Use after changing a web game, when it is slow, stutters or shows a blank screen, or when the user wants to publish or share it. Not for testing ordinary websites.
---

# Check and publish

## Check every change

Start the game, then run the script from the game's folder. It uses the Edge or Chrome already on the computer, so there is no browser to download.

```
npm install --save-dev playwright-core
node "${CLAUDE_SKILL_DIR}/scripts/check.mjs" http://localhost:5173/ --cams hero,top,side --seconds 30
```

1. **Fix everything under `problems` first.** The exit code is 1 while there are any.
2. **Open the pictures in `shots/` and look at them.** The script only notices a picture that is almost all one colour. You must notice a floating tree.
3. **Read `play`:** did the bot win, and how long did a frame take?
4. Run `npm test` and `npm run build` as well.
5. Say what you checked and what you could not.

The script relies on the switches from the `web-game-setup` starter: `?cam`, `?hud=0`, `?seed`, `?freeze`, `?auto` and `window.__game`. If a game has none, offer to add them. Frame times mean nothing if the note says no graphics card was used.

What a script cannot tell you: whether it is fun, fair, clear or pleasant to hear. Ask the user to play for five minutes, and ask where they hesitated.

## When it is slow

Measure first, on the device it is for. The budget for 60 frames a second is 16.7 ms, and 33 ms for 30. Change one thing, and measure again. Try these in order:

1. **Pixels:** cap the pixel ratio at 2, or 1.5 on phones. Quick test: make the window very small. If that fixes it, pixels are the problem.
2. **Draw calls:** read `renderer.info.render.calls`. Aim for under 100 on phones. Merge still parts that share a material, and use `InstancedMesh` for repeats.
3. **Big maps:** split them into chunks, so parts out of view are skipped. One merged map is always drawn whole.
4. **Shadows:** one light with a 1024 map. Post-processing should be optional.
5. **Stutter when something first appears:** prepare it during loading with `await renderer.compileAsync(scene, camera)`.
6. **Slowly getting worse:** objects are created every frame, or removed ones were never released with `dispose()`.
7. **The page around it:** remove `backdrop-filter` and other blur over the canvas.

Two traps: `mergeGeometries` returns null if some pieces have an index and others do not. After moving instances, call `computeBoundingSphere()`, or they can vanish.

## On a real phone

A computer's phone view shows the layout, not the speed or heat.

1. Run `npm run dev -- --host`. It prints a Network address.
2. The user opens that address on a phone on the same Wi-Fi. Windows may ask to allow Node through the firewall: private networks only.
3. Play for ten minutes, because phones slow down as they warm up.
4. Check that buttons are reachable by thumb, the page does not scroll or zoom, and sound starts after the first touch.

## Before publishing

1. Run `npm run build`, then `npm run preview`, and run the check on that address. The built version can fail where the development one works.
2. Paths must be relative. Upper and lower case must match exactly, because Windows hides that mistake and web servers do not.
3. `ASSETS.md` covers every asset. Point out any made on a plan that does not allow commercial use.
4. Look for keys or passwords in the build. Everything in it is public.

**Never publish, upload or change a public page until the user says yes to that exact action.**

### itch.io

```
npm run build
C:/Windows/System32/tar.exe -a -c -f game.zip -C dist .
```

Use `tar`, which comes with Windows. PowerShell's `Compress-Archive` can write paths that web servers do not understand.

The user then uploads `game.zip` on itch.io: kind of project **HTML**, tick **This file will be played in the browser**, and set the size. Limits after unpacking: 1,000 files, 500 MB in total, 200 MB for one file. itch.io also asks creators to fill in **AI Disclosure** if generated art, sound, text or code is in the game.

### GitHub Pages

The starter's `base: "./"` already works in a subfolder. Use the workflow in Vite's guide to deployment, and set Pages to deploy from GitHub Actions.

After publishing, run the check once more on the live address, and let people play without signing in.
