import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Colab exposes the frontend, so the browser must use same-origin requests.
// Vite forwards them to FastAPI in the same Colab runtime.
const apiTarget = 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: true, // Private Colab preview has a variable proxy hostname.
    proxy: {
      '/api': { target: apiTarget, changeOrigin: true },
      '/health': { target: apiTarget, changeOrigin: true },
      '/docs': { target: apiTarget, changeOrigin: true },
      '/openapi.json': { target: apiTarget, changeOrigin: true },
    },
  },
})
