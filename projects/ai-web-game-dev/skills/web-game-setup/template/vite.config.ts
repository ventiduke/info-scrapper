import { defineConfig } from "vite";

export default defineConfig({
  // Relative paths, so the build works in a subfolder (GitHub Pages) and inside itch.io's frame.
  base: "./",
  // viewer.html is only for `npm run dev`. The published game is index.html.
});
