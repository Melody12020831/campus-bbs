<template>
  <section class="notification-page">
    <header class="notification-header panel">
      <div>
        <p class="panel-kicker">Notification Center</p>
        <h1>通知中心</h1>
        <p>共 {{ interactionStore.notificationCount }} 条通知，{{ interactionStore.unreadCount }} 条未读</p>
      </div>

      <button
        class="primary-button"
        type="button"
        :disabled="!interactionStore.hasUnread || loading"
        :title="interactionStore.hasUnread ? '将所有未读通知标记为已读' : '暂无未读通知'"
        @click="handleMarkAllRead"
      >
        {{ interactionStore.hasUnread ? '全部标记已读' : '暂无未读通知' }}
      </button>
    </header>

    <section class="notification-toolbar panel">
      <div class="filter-group" aria-label="通知类型筛选">
        <button
          v-for="option in typeOptions"
          :key="option.value"
          type="button"
          :class="{ active: activeType === option.value }"
          @click="handleTypeChange(option.value)"
        >
          {{ option.label }}
        </button>
      </div>

      <div class="filter-group" aria-label="已读状态筛选">
        <button
          v-for="option in readOptions"
          :key="option.value"
          type="button"
          :class="{ active: activeReadFilter === option.value }"
          @click="handleReadFilterChange(option.value)"
        >
          {{ option.label }}
        </button>
      </div>
    </section>

    <section class="selection-toolbar panel">
      <div class="selection-status">
        <strong>批量处理</strong>
        <span>已选择 {{ selectedIds.length }} 条未读通知</span>
      </div>

      <div class="selection-actions">
        <button class="secondary-button" type="button" :disabled="!unreadVisibleNotifications.length" @click="selectVisibleUnread">
          选择当前未读
        </button>
        <button class="secondary-button" type="button" :disabled="!selectedIds.length" @click="clearSelected">
          清空选择
        </button>
        <button class="primary-button" type="button" :disabled="!selectedIds.length || loading" @click="handleMarkSelectedRead">
          选中标记已读
        </button>
      </div>
    </section>

    <section class="notification-list panel">
      <div v-if="loading" class="notification-state">正在加载通知…</div>
      <div v-else-if="!visibleNotifications.length" class="notification-state">当前筛选下暂无通知</div>
      <template v-else>
        <article
          v-for="notification in visibleNotifications"
          :key="notification.id"
          class="selectable-notification"
        >
          <label class="notification-select">
            <input
              type="checkbox"
              :checked="selectedIds.includes(notification.id)"
              :disabled="notification.is_read"
              :aria-label="`选择通知 ${notification.id}`"
              @change="toggleSelected(notification.id, $event.target.checked)"
            />
          </label>
          <NotificationItem
            :notification="notification"
            @read="removeSelected(notification.id)"
          />
        </article>
      </template>
    </section>

    <footer class="notification-pagination">
      <button
        class="secondary-button"
        type="button"
        :disabled="loading || interactionStore.currentPage <= 1"
        @click="loadPage(interactionStore.currentPage - 1)"
      >
        上一页
      </button>
      <span>第 {{ interactionStore.currentPage }} 页</span>
      <button
        class="secondary-button"
        type="button"
        :disabled="loading || !interactionStore.nextPage"
        @click="loadPage(interactionStore.currentPage + 1)"
      >
        下一页
      </button>
    </footer>
  </section>
</template>

/**
 * 通知列表页面：支持类型和已读状态筛选
 */
<script setup>
import { computed, onMounted, ref } from 'vue'

import NotificationItem from '../../components/notification/NotificationItem.vue'
import { useAppStore } from '../../stores/app'
import { useInteractionStore } from '../../stores/interaction'

const appStore = useAppStore()
const interactionStore = useInteractionStore()
const loading = ref(false)
const selectedIds = ref([])

const typeOptions = [
  { label: '全部', value: 'all' },
  { label: '点赞', value: 'like' },
  { label: '评论', value: 'comment' },
  { label: '回复', value: 'reply' },
  { label: '关注', value: 'follow' },
  { label: '收藏', value: 'favorite' },
  { label: '系统', value: 'system' },
]

const readOptions = [
  { label: '全部', value: 'all' },
  { label: '未读', value: 'unread' },
  { label: '已读', value: 'read' },
]

const activeType = computed(() => interactionStore.notificationType)
const activeReadFilter = computed(() => interactionStore.readFilter)
const visibleNotifications = computed(() => {
  if (activeType.value === 'all') {
    return interactionStore.notifications
  }
  return interactionStore.notifications.filter((item) => item.type === activeType.value)
})
const unreadVisibleNotifications = computed(() => visibleNotifications.value.filter((item) => !item.is_read))

onMounted(() => {
  void loadPage(1)
})

/** 包装异步操作：自动管理 loading 状态并处理错误 */
async function runWithLoading(task, errorMessage) {
  loading.value = true
  try {
    return await task()
  } catch (error) {
    appStore.pushToast(error?.message || errorMessage, 'error')
    return null
  } finally {
    loading.value = false
  }
}

/** 加载指定页的通知 */
function loadPage(page) {
  clearSelected()
  return runWithLoading(
    () => interactionStore.loadNotifications({ page }),
    '通知加载失败',
  )
}

/** 切换通知类型筛选 */
function handleTypeChange(type) {
  clearSelected()
  return runWithLoading(
    () => interactionStore.setNotificationType(type),
    '筛选失败',
  )
}

/** 切换已读/未读筛选 */
function handleReadFilterChange(filter) {
  clearSelected()
  return runWithLoading(
    () => interactionStore.setReadFilter(filter),
    '筛选失败',
  )
}

async function handleMarkAllRead() {
  clearSelected()
  await runWithLoading(
    () => interactionStore.markAllRead(),
    '操作失败',
  )
  appStore.pushToast('所有通知已标记为已读', 'success')
}

function toggleSelected(notificationId, checked) {
  if (checked) {
    selectedIds.value = [...new Set([...selectedIds.value, notificationId])]
    return
  }
  removeSelected(notificationId)
}

function removeSelected(notificationId) {
  selectedIds.value = selectedIds.value.filter((id) => id !== notificationId)
}

function selectVisibleUnread() {
  selectedIds.value = unreadVisibleNotifications.value.map((item) => item.id)
}

function clearSelected() {
  selectedIds.value = []
}

async function handleMarkSelectedRead() {
  const markedCount = await runWithLoading(
    () => interactionStore.markManyRead(selectedIds.value),
    '操作失败',
  )
  clearSelected()
  if (markedCount) {
    appStore.pushToast(`已将 ${markedCount} 条通知标记为已读`, 'success')
  }
}
</script>

<style scoped>
.notification-page {
  display: grid;
  gap: 16px;
}

.notification-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 24px;
}

.notification-header h1 {
  margin: 0 0 8px;
  font-size: 1.7rem;
  font-weight: 400;
  letter-spacing: 2px;
  text-transform: uppercase;
}

.notification-header p:last-child {
  margin: 0;
  color: var(--text-secondary);
}

.notification-toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 14px;
  padding: 14px;
}

.selection-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 14px;
}

.selection-status {
  display: grid;
  gap: 4px;
}

.selection-status span {
  color: var(--text-secondary);
}

.selection-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: flex-end;
}

.filter-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.filter-group button {
  min-height: 36px;
  padding: 0 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius-full);
  background: transparent;
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
}

.filter-group button.active {
  color: #FFFFFF;
  border-color: var(--accent);
  background: var(--accent);
}

.notification-list {
  display: grid;
  gap: 12px;
  padding: 16px;
}

.selectable-notification {
  display: grid;
  grid-template-columns: 34px minmax(0, 1fr);
  gap: 10px;
  align-items: start;
}

.notification-select {
  display: grid;
  place-items: center;
  min-height: 48px;
}

.notification-select input {
  width: 18px;
  height: 18px;
}

.notification-state {
  min-height: 180px;
  display: grid;
  place-items: center;
  color: var(--text-secondary);
}

.notification-pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: var(--text-secondary);
}

@media (max-width: 720px) {
  .notification-header {
    align-items: stretch;
    flex-direction: column;
  }

  .notification-header .primary-button {
    width: 100%;
  }

  .selection-toolbar {
    align-items: stretch;
    flex-direction: column;
  }

  .selection-actions {
    justify-content: stretch;
  }

  .selection-actions button {
    flex: 1 1 160px;
  }
}
</style>
