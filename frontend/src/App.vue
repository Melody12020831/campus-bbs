<template>
  <div class="app-root">
    <RouterView />
    <LoadingOverlay />
    <ToastHost />
  </div>
</template>

/**
 * 根组件：挂载路由视图、全局 Loading 遮罩和 Toast 容器
 */
<script setup>
import { onMounted } from 'vue'
import { RouterView } from 'vue-router'
import LoadingOverlay from './components/common/LoadingOverlay.vue'
import ToastHost from './components/common/ToastHost.vue'
import { useUserStore } from './stores/user'
import { useThemeStore } from './stores/theme'

const userStore = useUserStore()
const themeStore = useThemeStore()
themeStore.init()

onMounted(() => {
  void userStore.bootstrap()
})
</script>
