import { defineStore } from 'pinia'

let toastSeed = 0

export const useAppStore = defineStore('app', {
  state: () => ({
    ready: false,
    loadingCount: 0,
    toasts: [],
  }),
  actions: {
    markReady() {
      this.ready = true
    },
    showLoading() {
      this.loadingCount += 1
    },
    hideLoading() {
      this.loadingCount = Math.max(0, this.loadingCount - 1)
    },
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
    removeToast(id) {
      this.toasts = this.toasts.filter((item) => item.id !== id)
    },
  },
})
