<template>
  <div class="toast-host" aria-live="polite">
    <div v-for="toast in toasts" :key="toast.id" class="toast-card" :class="`toast-${toast.type}`">
      <span>{{ toast.message }}</span>
      <button type="button" class="toast-close" @click="dismiss(toast.id)">×</button>
    </div>
  </div>
</template>

/**
 * Toast 通知容器：渲染 appStore.toasts 列表
 */
<script setup>
import { computed } from 'vue'
import { useAppStore } from '../../stores/app'

const appStore = useAppStore()
const toasts = computed(() => appStore.toasts)

function dismiss(id) {
  appStore.removeToast(id)
}
</script>
