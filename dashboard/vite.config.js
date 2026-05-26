import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": { target: "http://localhost:8000", changeOrigin: true },
      "/agent": { target: "http://localhost:8000", changeOrigin: true },
      "/keywords": { target: "http://localhost:8000", changeOrigin: true },
      "/changes": { target: "http://localhost:8000", changeOrigin: true },
      "/experiments": { target: "http://localhost:8000", changeOrigin: true },
      "/health": { target: "http://localhost:8000", changeOrigin: true },
    },
  },
});
