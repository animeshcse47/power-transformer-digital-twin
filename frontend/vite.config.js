import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/sensor': 'http://localhost:8000',
      '/ml':     'http://localhost:8000',
      '/simulator': 'http://localhost:8000',
    },
  },
})
