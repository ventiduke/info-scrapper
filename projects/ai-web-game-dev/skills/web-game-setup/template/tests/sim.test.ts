import { expect, test } from "vitest";
import { autopilot, createState, step, TUNING } from "../src/sim";

test("the same seed and input give the same game", () => {
  const play = () => {
    const state = createState(7);
    for (let i = 0; i < 600; i++) step(state, autopilot(state));
    return state;
  };
  expect(play()).toEqual(play());
});

test("every one of 500 layouts can be finished within 90 seconds", () => {
  for (let seed = 0; seed < 500; seed++) {
    const state = createState(seed);
    while (!state.won && state.tick < 90 * 60) step(state, autopilot(state));
    expect(state.won, `seed ${seed}`).toBe(true);
  }
});

test("the player cannot leave the arena", () => {
  const state = createState(1);
  for (let i = 0; i < 1000; i++) step(state, { x: 1, z: 1 });
  expect(state.player.x).toBeLessThanOrEqual(TUNING.arena);
  expect(state.player.z).toBeLessThanOrEqual(TUNING.arena);
});
