import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    // MapLibre is one large chunk on its own, loaded only when Map v2 shows
    chunkSizeWarningLimit: 1100,
  },
})
