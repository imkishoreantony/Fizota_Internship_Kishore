import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// In development the UI calls /api and /uploads on its own address,
// and Vite passes those calls on to the Flask backend.
const backend = "http://127.0.0.1:5000";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": backend, "/uploads": backend } },
});
