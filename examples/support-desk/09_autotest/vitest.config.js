import path from "node:path";
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

// 05_react の画面を、そのまま読み込む。react が 2 つ読み込まれないよう、この package の node_modules に向ける
const nm = (name) => path.resolve(import.meta.dirname, "node_modules", name);

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { react: nm("react"), "react-dom": nm("react-dom"), "react-router-dom": nm("react-router-dom") },
    dedupe: ["react", "react-dom", "react-router-dom"],
  },
  server: { fs: { allow: [".."] } },
  test: { environment: "jsdom", setupFiles: ["./setup.js"], include: ["*.test.jsx"], restoreMocks: true },
});
