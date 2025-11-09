import { defineConfig } from "vite";

// Vite config without React-specific plugin.
// JSX/TSX are still handled by Vite/esbuild because tsconfig has "jsx": "react-jsx".

export default defineConfig({
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000", // backend FastAPI (when you run it)
    },
  },
});
