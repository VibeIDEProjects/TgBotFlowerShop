import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, host: true },
  // Проксируем API на бэкенд во время разработки.
  // В проде фронт и API за одним доменом / задаётся VITE_API_BASE.
});
