// Loads GLB files, including ones compressed with Draco, Meshopt or KTX2.
import * as THREE from "three";
import { DRACO_GLTF_CONFIG, DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { GLTFLoader, type GLTF } from "three/addons/loaders/GLTFLoader.js";
import { KTX2Loader } from "three/addons/loaders/KTX2Loader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { clone } from "three/addons/utils/SkeletonUtils.js";

const base = import.meta.env.BASE_URL;

export function createAssets(renderer: THREE.WebGLRenderer) {
  // Three.js points to its own decoder files, and Vite puts them in the build. Nothing to copy.
  const draco = new DRACOLoader().setDecoderPath(DRACO_GLTF_CONFIG);
  const ktx2 = new KTX2Loader().detectSupport(renderer); // required, or KTX2 files fail to load
  const loader = new GLTFLoader().setDRACOLoader(draco).setKTX2Loader(ktx2).setMeshoptDecoder(MeshoptDecoder);
  const cache = new Map<string, Promise<GLTF>>();

  /** `path` is inside public/, for example "models/hero.glb". Each file is fetched once. */
  function load(path: string): Promise<GLTF> {
    let file = cache.get(path);
    if (!file) cache.set(path, (file = loader.loadAsync(base + path)));
    return file;
  }

  /** A separate copy to place in the scene. Safe for characters with a skeleton. */
  async function spawn(path: string) {
    const gltf = await load(path);
    const object = clone(gltf.scene);
    object.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.castShadow = o.receiveShadow = true; });
    const mixer = new THREE.AnimationMixer(object);
    const actions = new Map(gltf.animations.map((clip) => [clip.name, mixer.clipAction(clip)]));
    return { object, mixer, actions };
  }

  return { load, spawn };
}
