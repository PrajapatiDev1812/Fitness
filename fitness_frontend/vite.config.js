import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,        // Fixed port — easy to remember
    strictPort: true,  // Fail if 3000 is busy, don't silently pick another
  },
})
