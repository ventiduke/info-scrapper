// Opens a browser game in real Edge or Chrome, takes pictures, lets it play itself, and reports problems.
//
//   npm install --save-dev playwright-core
//   node check.mjs http://localhost:5173/ [--cams hero,top,side] [--seconds 15] [--out shots] [--headed]
//
// It works best with the switches from the web-game-setup starter (?cam ?hud ?seed ?freeze ?auto and
// window.__game). Without them it still opens the page, takes pictures and reads the errors.
// Exit code 1 means it found a problem.
import { mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

const { values: args, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    cams: { type: "string", default: "hero,top,side" },
    seconds: { type: "string", default: "15" },
    out: { type: "string", default: "shots" },
    headed: { type: "boolean", default: false },
  },
});
const start = positionals[0];
if (!start) { console.error("Give the address of the running game, for example http://localhost:5173/"); process.exit(2); }

// The skill folder has no packages of its own, so use the ones in the game's folder.
let chromium;
try {
  const require = createRequire(pathToFileURL(resolve("package.json")));
  ({ chromium } = require("playwright-core"));
} catch {
  console.error("Run this from the game's folder, after: npm install --save-dev playwright-core");
  process.exit(2);
}

let browser;
for (const channel of ["msedge", "chrome"]) {
  try {
    browser = await chromium.launch({ channel, headless: !args.headed, args: ["--use-angle=d3d11", "--ignore-gpu-blocklist"] });
    break;
  } catch { /* not installed: try the next one */ }
}
if (!browser) { console.error("Neither Edge nor Chrome could be started."); process.exit(2); }

const problems = [];
const pictures = [];
let hookless = false;
mkdirSync(args.out, { recursive: true });

const address = (switches) => {
  const url = new URL(start);
  for (const [key, value] of Object.entries(switches)) url.searchParams.set(key, value);
  return url.href;
};

async function open(name, switches, size = { width: 1280, height: 720 }, extra = {}) {
  const context = await browser.newContext({ viewport: size, ...extra });
  const page = await context.newPage();
  // Missing files are reported below with their address, which the console message leaves out.
  page.on("console", (m) => { if (m.type() === "error" && !m.text().startsWith("Failed to load resource")) problems.push(`${name}: console error: ${m.text()}`); });
  page.on("requestfailed", (r) => { if (!r.failure()?.errorText.includes("ABORTED")) problems.push(`${name}: could not load ${r.url()}`); });
  page.on("pageerror", (e) => problems.push(`${name}: the page crashed: ${e.message}`));
  page.on("response", (r) => { if (r.status() >= 400 && !r.url().endsWith("/favicon.ico")) problems.push(`${name}: ${r.status()} for ${r.url()}`); });
  const answer = await page.goto(address(switches), { waitUntil: "load" });
  if (answer && !answer.ok()) throw new Error(`the address answered ${answer.status()}`);
  // Wait for the game to say it is ready. A game without that hook gets a few seconds instead.
  await page.waitForFunction(() => window.__game, null, { timeout: 5000 }).catch(() => { hookless = true; });
  if (!hookless) await page.waitForFunction(() => window.__game.ready, null, { timeout: 20000 }).catch(() => problems.push(`${name}: the game never became ready`));
  await page.waitForTimeout(500);
  return { page, context };
}

/** Saves a picture and says how much is in it. An empty scene is almost all one colour. */
async function picture(page, name) {
  const path = join(args.out, `${name}.png`);
  const png = await page.screenshot({ path });
  const spread = await page.evaluate(async (data) => {
    const image = await createImageBitmap(await (await fetch(`data:image/png;base64,${data}`)).blob());
    const canvas = new OffscreenCanvas(64, 64);
    const context = canvas.getContext("2d");
    context.drawImage(image, 0, 0, 64, 64);
    const pixels = context.getImageData(0, 0, 64, 64).data;
    let sum = 0, squares = 0;
    for (let i = 0; i < pixels.length; i += 4) {
      const light = (pixels[i] + pixels[i + 1] + pixels[i + 2]) / 3;
      sum += light; squares += light * light;
    }
    const n = pixels.length / 4;
    return Math.sqrt(Math.max(0, squares / n - (sum / n) ** 2));
  }, png.toString("base64")).catch(() => null);
  if (spread !== null && spread < 1.5) problems.push(`${name}: the picture is almost all one colour`);
  pictures.push(path);
}

async function still(name, switches, size, extra) {
  const { page, context } = await open(name, { hud: "0", seed: "1", freeze: "300", ...switches }, size, extra);
  await picture(page, name);
  const cost = await page.evaluate(() => window.__game && { draws: window.__game.draws, triangles: window.__game.triangles });
  await context.close();
  return [name, cost];
}

async function play() {
  const { page, context } = await open("play", { auto: "1", seed: "1" });
  const result = await page.evaluate((seconds) => new Promise((done) => {
    const gl = document.createElement("canvas").getContext("webgl2");
    const about = gl?.getExtension("WEBGL_debug_renderer_info");
    const card = about ? gl.getParameter(about.UNMASKED_RENDERER_WEBGL) : "unknown";
    const frames = [];
    const from = performance.now();
    let last = from;
    requestAnimationFrame(function tick(now) {
      if (now > last) frames.push(now - last);
      last = now;
      if (now - from < seconds * 1000 && !window.__game?.state?.won) return requestAnimationFrame(tick);
      frames.sort((a, b) => a - b);
      const at = (part) => +(frames[Math.floor(frames.length * part)] ?? 0).toFixed(1);
      const { won = null, score = null, tick: ticks = null } = window.__game?.state ?? {};
      done({ card, seconds: +((now - from) / 1000).toFixed(1), frame_ms: { typical: at(0.5), slowest_5_percent: at(0.95) }, won, score, ticks });
    });
  }), Number(args.seconds));
  await picture(page, "play");
  await context.close();
  return result;
}

let views = [], played;
try {
  const cams = args.cams.split(",").filter(Boolean);
  for (const cam of cams) {
    views.push(await still(cam, { cam }));
    if (hookless) break; // without the hooks every camera would show the same view
  }
  views.push(await still("phone", {}, { width: 390, height: 844 }, { deviceScaleFactor: 2, hasTouch: true, isMobile: true }));
  played = await play(); // alone, so nothing else slows it down
} catch (error) {
  problems.push(`the check stopped early: ${error.message.split("\n")[0]}`);
}
await browser.close();

const notes = [];
if (hookless) notes.push("The game has no window.__game, so only one camera was used, and self-play and draw calls could not be checked.");
if (/swiftshader|basic render|llvmpipe/i.test(played?.card ?? "")) notes.push("No graphics card was used, so ignore the frame times.");
if (played?.won === false) notes.push(`The self-play had not finished after ${played.seconds} seconds. Try a longer --seconds.`);
notes.push("A computer says nothing about a phone's speed. Test on a real one.");
console.log(JSON.stringify({ ok: !problems.length, problems, views: Object.fromEntries(views), play: played, pictures, notes }, null, 1));
process.exit(problems.length ? 1 : 0);
