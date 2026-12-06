import { defineConfig } from "@playwright/test";

// ビルドした 05_react（dist）を、vite preview で配信して試験する（file:// では、module が読み込めない）
// ブラウザは、この PC の Chrome を使う（channel: "chrome"）。ブラウザの取得（playwright install）は不要
export default defineConfig({
  testDir: ".",
  testMatch: "*.spec.js",
  reporter: "list",
  use: { baseURL: "http://127.0.0.1:4173", channel: "chrome" },
  webServer: {
    command: "npm --prefix ../05_react run build && npm --prefix ../05_react run preview -- --host 127.0.0.1 --port 4173 --strictPort",
    url: "http://127.0.0.1:4173",
    reuseExistingServer: false,
    timeout: 120000,
  },
});
