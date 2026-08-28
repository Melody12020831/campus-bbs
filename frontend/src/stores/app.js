import { defineStore } from 'pinia'

let toastSeed = 0

// 全局应用状态：控制加载、Toast 通知和就绪状态
export const useAppStore = defineStore('app', {
  state: () => ({
    ready: false,
    loadingCount: 0,
    toasts: [],
  }),
  actions: {
    /** 标记应用初始化完成 */
    markReady() {
      this.ready = true
    },
    /** 显示全局加载状态（计数 +1） */
    showLoading() {
      this.loadingCount += 1
    },
    /** 隐藏全局加载状态（计数 -1，不低于 0） */
    hideLoading() {
      this.loadingCount = Math.max(0, this.loadingCount - 1)
    },
    /** 推送一条 Toast 通知，duration=0 时不自动关闭 */
    pushToast(message, type = 'info', duration = 2600) {
      const id = `toast-${Date.now()}-${toastSeed++}`
      this.toasts.push({ id, message, type })
      if (duration > 0) {
        setTimeout(() => {
          this.removeToast(id)
        }, duration)
      }
      return id
    },
    /** 根据 ID 移除指定的 Toast */
    removeToast(id) {
      this.toasts = this.toasts.filter((item) => item.id !== id)
    },
  },
})
