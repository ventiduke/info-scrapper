// A test room for one model, or two versions side by side:
//   viewer.html?model=models/hero.glb
//   viewer.html?model=models/hero.glb&compare=models/hero-original.glb&clip=walk&view=front
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { createAssets } from "./assets";

const query = new URLSearchParams(location.search);
const info = document.getElementById("info")!;
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.NeutralToneMapping; // keeps colours close to the texture
document.body.prepend(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color("#b9c2c9");
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.6;
const sun = new THREE.DirectionalLight("#ffffff", 1.5);
sun.position.set(3, 6, 4);
sun.castShadow = true;
sun.shadow.normalBias = 0.03; // stops fine stripes on flat faces
scene.add(sun, new THREE.GridHelper(10, 10, "#59636b", "#98a3ab")); // one square is one metre
const camera = new THREE.PerspectiveCamera(35, innerWidth / innerHeight, 0.01, 200);
const controls = new OrbitControls(camera, renderer.domElement);

const assets = createAssets(renderer);
const paths = [query.get("model"), query.get("compare")].filter((p): p is string => Boolean(p));
const mixers: THREE.AnimationMixer[] = [];
const report: Record<string, unknown>[] = [];
const whole = new THREE.Box3();

try {
  if (!paths.length) throw new Error("Add ?model=models/your-file.glb to the address");
  for (const path of paths) {
    const { object, mixer, actions } = await assets.spawn(path);
    object.updateMatrixWorld(true); // a character with a skeleton is measured wrongly without this
    const box = new THREE.Box3().setFromObject(object, true);
    const size = box.getSize(new THREE.Vector3());
    if (whole.isEmpty() === false) object.position.x = whole.max.x + 0.3 - box.min.x;
    scene.add(object);
    object.updateMatrixWorld(true);
    whole.union(new THREE.Box3().setFromObject(object, true));
    let triangles = 0;
    const parts: string[] = [];
    object.traverse((o) => {
      const mesh = o as THREE.Mesh;
      if (!mesh.isMesh) return;
      parts.push(mesh.name);
      triangles += (mesh.geometry.index?.count ?? mesh.geometry.attributes.position.count) / 3;
    });
    const wanted = actions.get(query.get("clip") ?? "") ?? actions.values().next().value;
    if (wanted) { wanted.play(); mixers.push(mixer); }
    report.push({ path, triangles, parts, size: size.toArray().map((n) => +n.toFixed(3)), floor: +box.min.y.toFixed(3), clips: [...actions.keys()] });
  }
  const middle = whole.getCenter(new THREE.Vector3());
  const reach = whole.getSize(new THREE.Vector3()).length() * 1.7;
  const VIEWS: Record<string, [number, number, number]> = { front: [0, 0.1, 1], side: [1, 0.1, 0], back: [0, 0.1, -1], angle: [0.7, 0.45, 0.8] };
  const [x, y, z] = VIEWS[query.get("view") ?? "angle"] ?? VIEWS.angle;
  camera.position.copy(middle).add(new THREE.Vector3(x, y, z).normalize().multiplyScalar(reach));
  controls.target.copy(middle);
  controls.update();
  info.textContent = report.map((r) => `${r.path}\n${r.triangles} triangles, ${(r.parts as string[]).length} parts, ${(r.size as number[]).join(" × ")} m\nClips: ${(r.clips as string[]).join(", ") || "none"}`).join("\n\n");
} catch (error) {
  info.textContent = `Could not load: ${(error as Error).message}`;
  console.error(error);
}

const at = query.get("time"); // ?time=0.5 holds the animation at half a second
if (at) mixers.forEach((m) => m.setTime(Number(at)));
let last = performance.now();
renderer.setAnimationLoop((now) => {
  if (!at) mixers.forEach((m) => m.update((now - last) / 1000));
  last = now;
  renderer.render(scene, camera);
});
addEventListener("resize", () => {
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
});
declare global { interface Window { __viewer?: unknown } }
window.__viewer = { ready: true, report };
