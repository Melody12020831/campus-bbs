import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000', // 代理 API 请求到后端服务器，仅限开发环境使用
      '/media': 'http://localhost:8000',
    },
  },
})
