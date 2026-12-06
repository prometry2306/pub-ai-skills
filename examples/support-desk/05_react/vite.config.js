import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// base を "./" にして、dist を、どのフォルダに置いても読み込めるようにする。
// ただし、file:// では、ブラウザが module の読み込みを止めるため、npm run preview などで開く
export default defineConfig({ plugins: [react()], base: "./" });
