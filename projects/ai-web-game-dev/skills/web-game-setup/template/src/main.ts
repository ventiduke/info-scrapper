import * as THREE from "three";
import { options } from "./options";
import { autopilot, createState, step, STEP, TUNING, type Input } from "./sim";

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); // 1.5 is kinder to phones
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.body.prepend(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color("#9fb4c4");
const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 100);
scene.add(new THREE.HemisphereLight("#dcecf7", "#6d6558", 1.6));
const sun = new THREE.DirectionalLight("#fff2dd", 2.4);
sun.position.set(6, 12, 4);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
sun.shadow.normalBias = 0.03; // stops fine stripes on flat faces
Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, far: 40 });
scene.add(sun);

// Grey boxes first. Replace them with real models once the game is fun.
const size = TUNING.arena * 2 + 1;
const ground = new THREE.Mesh(new THREE.BoxGeometry(size, 0.2, size), new THREE.MeshStandardMaterial({ color: "#8d938f" }));
ground.position.y = -0.1;
ground.receiveShadow = true;
const player = new THREE.Mesh(new THREE.BoxGeometry(0.6, 1.8, 0.6).translate(0, 0.9, 0), new THREE.MeshStandardMaterial({ color: "#d06a3a" }));
player.castShadow = true;
scene.add(ground, player);

const state = createState(options.seed);
const orbs = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.3, 1), new THREE.MeshStandardMaterial({ color: "#f2c94c" }), state.orbs.length);
orbs.castShadow = true;
scene.add(orbs);

const hud = document.getElementById("hud")!;
hud.hidden = !options.hud;

// --- input: arrow keys, WASD, or hold a finger or the mouse where you want to go ---

const keys = new Set<string>();
addEventListener("keydown", (e) => keys.add(e.code));
addEventListener("keyup", (e) => keys.delete(e.code));
addEventListener("blur", () => keys.clear());
let pointer: THREE.Vector2 | null = null;
const aim = (e: PointerEvent) => { pointer = new THREE.Vector2((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2); };
renderer.domElement.addEventListener("pointerdown", aim);
renderer.domElement.addEventListener("pointermove", (e) => { if (pointer) aim(e); });
for (const end of ["pointerup", "pointercancel"]) addEventListener(end, () => { pointer = null; });

const ray = new THREE.Raycaster();
const floor = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
const target = new THREE.Vector3();

function readInput(): Input {
  if (options.auto) return autopilot(state);
  const down = (...codes: string[]) => (codes.some((c) => keys.has(c)) ? 1 : 0);
  const input = { x: down("KeyD", "ArrowRight") - down("KeyA", "ArrowLeft"), z: down("KeyS", "ArrowDown") - down("KeyW", "ArrowUp") };
  if (pointer && !input.x && !input.z) {
    ray.setFromCamera(pointer, camera);
    if (ray.ray.intersectPlane(floor, target)) {
      const x = target.x - state.player.x, z = target.z - state.player.z;
      if (Math.hypot(x, z) > 0.3) return { x, z };
    }
  }
  return input;
}

// --- drawing ---

const CAMERAS: Record<string, [number, number, number]> = { hero: [9, 6, 12], top: [0, 26, 0.01], side: [0, 3, 18] };
const matrix = new THREE.Matrix4();

function draw() {
  const p = state.player;
  player.position.set(p.x, 0, p.z);
  player.rotation.y = p.heading;
  state.orbs.forEach((orb, i) => orbs.setMatrixAt(i, orb.taken ? matrix.makeScale(0, 0, 0) : matrix.makeTranslation(orb.x, 0.6, orb.z)));
  orbs.instanceMatrix.needsUpdate = true;
  orbs.computeBoundingSphere(); // without this, moved instances can vanish
  const fixed = options.cam && CAMERAS[options.cam];
  if (fixed) { camera.position.set(...fixed); camera.lookAt(0, 0, 0); }
  else { camera.position.set(p.x, 9, p.z + 9); camera.lookAt(p.x, 0.5, p.z); }
  hud.textContent = state.won ? "All collected" : `${state.score} of ${state.orbs.length}`;
  renderer.render(scene, camera);
}

function resize() {
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
}
addEventListener("resize", resize);
resize();

// The rules always run at 60 steps a second, however fast the screen is.
let last = 0;
let owed = 0;
function frame(now: number) {
  owed = Math.min(owed + (now - last) / 1000, 0.25); // after a pause, do not try to catch up
  last = now;
  while (owed >= STEP) { step(state, readInput()); owed -= STEP; }
  draw();
}

await renderer.compileAsync(scene, camera); // prepare shaders now, not in the middle of play
if (options.freeze !== null) {
  for (let i = 0; i < options.freeze; i++) step(state, readInput());
  renderer.setAnimationLoop(draw);
} else {
  last = performance.now();
  renderer.setAnimationLoop(frame);
}

// Test scripts read this. It must only describe the game, never change it.
declare global { interface Window { __game?: unknown } }
window.__game = { ready: true, state, get draws() { return renderer.info.render.calls; }, get triangles() { return renderer.info.render.triangles; } };
