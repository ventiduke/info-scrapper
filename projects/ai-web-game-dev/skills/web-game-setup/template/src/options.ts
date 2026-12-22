// Switches in the address, used for testing:
//   ?cam=hero|top|side   a fixed camera, for screenshots that can be compared
//   ?hud=0               hide the interface
//   ?seed=7              the same layout every time
//   ?auto                the game plays itself
//   ?freeze=300          play 300 ticks at once, then stop, so every screenshot shows the same moment
const query = new URLSearchParams(location.search);

export const options = {
  cam: query.get("cam"),
  hud: query.get("hud") !== "0",
  seed: Number(query.get("seed") ?? 1),
  auto: query.has("auto"),
  freeze: query.has("freeze") ? Number(query.get("freeze")) : null,
};
