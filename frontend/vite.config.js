import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  // During development, run the API next to this with: python api/index.py
  server: { proxy: { '/api': 'http://127.0.0.1:5001' } },
})
