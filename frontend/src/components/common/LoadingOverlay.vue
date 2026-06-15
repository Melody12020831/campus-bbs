<template>
  <div v-if="isVisible" class="loading-overlay" role="status" aria-live="polite">
    <div class="loading-card panel">
      <div class="loading-spinner" />
      <p class="loading-text">正在加载…</p>
    </div>
  </div>
</template>

/**
 * 全局加载遮罩：监听 appStore.loadingCount 控制显隐
 */
<script setup>
import { computed } from 'vue'
import { useAppStore } from '../../stores/app'

const appStore = useAppStore()
const isVisible = computed(() => appStore.loadingCount > 0)
</script>
