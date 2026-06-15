import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  test: {
    testTimeout: 10000,
    hookTimeout: 10000,
    setupFiles: ['./tests/setup.js'],
  },
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000', // 代理 API 请求到后端服务器，仅限开发环境使用
      '/media': 'http://127.0.0.1:8000',
    },
  },
})
