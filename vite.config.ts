import { defineConfig } from "vite";

export default defineConfig({
  build: {
    outDir: "src/static/dist",
    lib: {
      entry: "frontend/quadro.ts",
      formats: ["es"],
      fileName: () => "quadro.js",
    },
  },
});
