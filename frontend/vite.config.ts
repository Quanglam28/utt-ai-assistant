import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    proxy: {
      '/api/v1/d8/cong-khai/': {
        target: process.env.VITE_API_URL || 'http://127.0.0.1:8003',
        changeOrigin: true,
      },
    },
  }
});
