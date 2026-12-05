import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Served from https://object-pl.github.io/object-engineering/
export default defineConfig({
  base: '/object-engineering/',
  plugins: [react()],
  server: { fs: { allow: ['..'] } },
});
