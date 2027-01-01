import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Relative paths, so the site also works from a sub-folder such as /duneline/
export default defineConfig({
  base: './',
  plugins: [react()],
  // one page per car
  build: { target: 'es2022', chunkSizeWarningLimit: 900, rollupOptions: { input: ['index.html', 'victoris/index.html', 'sierra/index.html', 'creta/index.html', 'seltos/index.html'] } },
})
