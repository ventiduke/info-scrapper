// The rules of the game. This file must never import Three.js or touch the page,
// so tests can run it thousands of times without a browser.
import { createRng } from "./rng";

export const STEP = 1 / 60; // seconds per tick

/** Everything you would want to tune by feel lives here. Distances are metres. */
export const TUNING = { speed: 6, acceleration: 30, arena: 10, reach: 0.9, orbs: 8 };

export interface Input { x: number; z: number } // each from -1 to 1
export interface Orb { x: number; z: number; taken: boolean }
export interface State {
  tick: number;
  player: { x: number; z: number; vx: number; vz: number; heading: number };
  orbs: Orb[];
  score: number;
  won: boolean;
}

export function createState(seed: number): State {
  const random = createRng(seed);
  const spot = () => (random() * 2 - 1) * (TUNING.arena - 1);
  return {
    tick: 0,
    player: { x: 0, z: 0, vx: 0, vz: 0, heading: 0 },
    orbs: Array.from({ length: TUNING.orbs }, () => ({ x: spot(), z: spot(), taken: false })),
    score: 0,
    won: false,
  };
}

const approach = (from: number, to: number, by: number) => (from < to ? Math.min(from + by, to) : Math.max(from - by, to));
const clamp = (v: number, limit: number) => Math.max(-limit, Math.min(limit, v));

/** Moves the game forward by one tick. */
export function step(state: State, input: Input): void {
  const p = state.player;
  const length = Math.max(1, Math.hypot(input.x, input.z));
  p.vx = approach(p.vx, (input.x / length) * TUNING.speed, TUNING.acceleration * STEP);
  p.vz = approach(p.vz, (input.z / length) * TUNING.speed, TUNING.acceleration * STEP);
  p.x = clamp(p.x + p.vx * STEP, TUNING.arena);
  p.z = clamp(p.z + p.vz * STEP, TUNING.arena);
  if (Math.hypot(p.vx, p.vz) > 0.1) p.heading = Math.atan2(p.vx, p.vz);
  for (const orb of state.orbs) {
    if (!orb.taken && Math.hypot(orb.x - p.x, orb.z - p.z) < TUNING.reach) {
      orb.taken = true;
      state.score++;
    }
  }
  state.won = state.score === state.orbs.length;
  state.tick++;
}

/** A simple player that uses the same input as a person. It proves the game can be finished. */
export function autopilot(state: State): Input {
  const { x, z } = state.player;
  let best: Orb | null = null;
  let nearest = Infinity;
  for (const orb of state.orbs) {
    const distance = Math.hypot(orb.x - x, orb.z - z);
    if (!orb.taken && distance < nearest) { best = orb; nearest = distance; }
  }
  if (!best || nearest === 0) return { x: 0, z: 0 };
  return { x: (best.x - x) / nearest, z: (best.z - z) / nearest };
}
