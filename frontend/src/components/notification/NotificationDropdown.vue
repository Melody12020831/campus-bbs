<template>
  <div ref="dropdownRef" class="notification-dropdown" @keydown.esc="handleClose">
    <button class="icon-button ghost notification-trigger" type="button" aria-label="通知" @click="toggleOpen">
      <span class="notification-icon">🔔</span>
      <span v-if="interactionStore.hasUnread" class="badge">{{ interactionStore.cappedUnreadCount }}</span>
    </button>

    <section v-if="open" class="notification-popover panel">
      <header class="dropdown-header">
        <div>
          <strong>通知</strong>
          <span>{{ interactionStore.unreadCount }} 条未读</span>
        </div>
        <button class="text-button" type="button" :disabled="!interactionStore.hasUnread" @click="handleReadAll">
          全部已读
        </button>
      </header>

      <div v-if="loading" class="dropdown-state">正在加载…</div>
      <div v-else-if="!previewItems.length" class="dropdown-state">暂无未读通知</div>
      <div v-else class="dropdown-list">
        <NotificationItem
          v-for="item in previewItems"
          :key="item.id"
          :notification="item"
          @opened="handleClose"
        />
      </div>

      <RouterLink class="dropdown-link" :to="{ name: 'notifications' }" @click="handleClose">
        查看全部通知
      </RouterLink>
    </section>
  </div>
</template>

/**
 * 通知下拉菜单：轮询未读预览，支持点击打开
 */
<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { useAppStore } from '../../stores/app'
import { useInteractionStore } from '../../stores/interaction'
import NotificationItem from './NotificationItem.vue'

const appStore = useAppStore()
const interactionStore = useInteractionStore()
const open = ref(false)
const loading = ref(false)
const dropdownRef = ref(null)

const previewItems = computed(() => interactionStore.previewNotifications.slice(0, 5))

onMounted(() => {
  interactionStore.startNotificationPolling()
  document.addEventListener('click', handleDocumentClick)
})

onBeforeUnmount(() => {
  interactionStore.stopNotificationPolling()
  document.removeEventListener('click', handleDocumentClick)
})

async function toggleOpen() {
  open.value = !open.value
  if (!open.value) {
    return
  }

  loading.value = true
  try {
    await interactionStore.loadUnreadPreview()
  } catch (error) {
    appStore.pushToast(error?.message || '通知加载失败', 'error')
  } finally {
    loading.value = false
  }
}

function handleClose() {
  open.value = false
}

function handleDocumentClick(event) {
  if (!open.value) {
    return
  }

  const dropdownElement = dropdownRef.value
  if (dropdownElement && !dropdownElement.contains(event.target)) {
    handleClose()
  }
}

async function handleReadAll() {
  try {
    await interactionStore.markAllRead()
    appStore.pushToast('已全部标记为已读', 'success')
  } catch (error) {
    appStore.pushToast(error?.message || '操作失败', 'error')
  }
}
</script>

<style scoped>
.notification-dropdown {
  position: relative;
}

.notification-trigger {
  position: relative;
}

.notification-popover {
  position: absolute;
  top: calc(100% + 12px);
  right: 0;
  z-index: 45;
  width: min(92vw, 420px);
  padding: 14px;
}

.dropdown-header {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: center;
  padding-bottom: 12px;
}

.dropdown-header div {
  display: grid;
  gap: 3px;
}

.dropdown-header span,
.dropdown-state {
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.text-button {
  min-height: 34px;
  padding: 0 10px;
  border: 0;
  border-radius: 8px;
  background: var(--color-accent-light);
  color: var(--accent);
  font-weight: 700;
}

.text-button:disabled {
  opacity: 0.5;
}

.dropdown-list {
  display: grid;
  gap: 10px;
  max-height: 360px;
  overflow: auto;
}

.dropdown-state {
  padding: 28px 12px;
  text-align: center;
}

.dropdown-link {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 40px;
  margin-top: 12px;
  border-radius: 8px;
  color: var(--accent);
  background: color-mix(in srgb, var(--color-accent), transparent 94%);
  font-weight: 700;
}

@media (max-width: 720px) {
  .notification-popover {
    right: -72px;
  }
}
</style>
