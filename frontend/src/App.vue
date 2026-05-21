<template>
  <div class="app-root">
    <RouterView />
    <LoadingOverlay />
    <ToastHost />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { RouterView } from 'vue-router'
import LoadingOverlay from './components/common/LoadingOverlay.vue'
import ToastHost from './components/common/ToastHost.vue'
import { useUserStore } from './stores/user'

const userStore = useUserStore()

onMounted(() => {
  void userStore.bootstrap()
})
</script>
