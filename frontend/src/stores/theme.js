import { defineStore } from 'pinia'

// 主题切换状态管理，支持 dark/light 模式，持久化到 localStorage
export const useThemeStore = defineStore('theme', {
  state: () => ({
    theme: (typeof localStorage !== 'undefined' && localStorage.getItem('theme')) || 'dark',
  }),
  actions: {
    /** 初始化主题：将当前主题值同步到 document 的 data-theme 属性 */
    init() {
      if (typeof document !== 'undefined') {
        document.documentElement.setAttribute('data-theme', this.theme)
      }
    },
    /** 切换 dark/light 主题，同时更新 localStorage 和 data-theme */
    toggle() {
      this.theme = this.theme === 'dark' ? 'light' : 'dark'
      if (typeof localStorage !== 'undefined') {
        localStorage.setItem('theme', this.theme)
      }
      if (typeof document !== 'undefined') {
        document.documentElement.setAttribute('data-theme', this.theme)
      }
    },
  },
})
