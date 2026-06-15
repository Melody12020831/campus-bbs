<template>
  <section class="admin-page">
    <div class="page-header">
      <h2>审计日志</h2>
    </div>

    <div class="filter-bar">
      <select v-model="filterAction" class="filter-select" @change="loadLogs">
        <option value="">全部操作类型</option>
        <option v-for="a in actionOptions" :key="a.value" :value="a.value">{{ a.label }}</option>
      </select>
      <select v-model="filterType" class="filter-select" @change="loadLogs">
        <option value="">全部对象类型</option>
        <option value="user">用户</option>
        <option value="post">帖子</option>
        <option value="comment">评论</option>
        <option value="board">板块</option>
        <option value="report">举报</option>
      </select>
    </div>

    <div v-if="loading" class="loading-text">加载中…</div>
    <div v-else-if="!logs.length" class="page-placeholder">暂无日志</div>
    <template v-else>
      <div class="table-wrap panel">
        <table class="data-table">
          <thead>
            <tr>
              <th>时间</th>
              <th>操作人</th>
              <th>操作</th>
              <th>对象</th>
              <th>详情</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in logs" :key="log.id">
              <td class="text-muted">{{ formatDate(log.created_at) }}</td>
              <td>{{ log.operator_name || '系统' }}</td>
              <td><span class="action-tag">{{ actionLabel(log.action) }}</span></td>
              <td class="text-muted">{{ log.target_type }} #{{ log.target_id }}</td>
              <td class="detail-cell">{{ log.detail || '-' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </section>
</template>

/**
 * 后台审计日志：按操作/操作人/目标类型筛选
 */
<script setup>
/** Audit log viewer: browse administrative actions with filters. */
import { onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import { formatDate } from '../../utils/format'

const adminStore = useAdminStore()

const logs = ref([])
const loading = ref(false)
const filterAction = ref('')
const filterType = ref('')

const actionOptions = [
  { value: 'change_role', label: '变更角色' },
  { value: 'ban_user', label: '封禁用户' },
  { value: 'unban_user', label: '解禁用户' },
  { value: 'delete_post', label: '删除帖子' },
  { value: 'pin_post', label: '置顶帖子' },
  { value: 'unpin_post', label: '取消置顶' },
  { value: 'feature_post', label: '加精帖子' },
  { value: 'unfeature_post', label: '取消加精' },
  { value: 'delete_comment', label: '删除评论' },
  { value: 'delete_board', label: '删除板块' },
  { value: 'assign_moderator', label: '任命版主' },
  { value: 'remove_moderator', label: '撤换版主' },
  { value: 'handle_report', label: '处理举报' },
]

const actionLabels = Object.fromEntries(actionOptions.map((a) => [a.value, a.label]))

function actionLabel(action) {
  return actionLabels[action] || action
}

/** 加载审计日志，支持按操作类型和目标类型筛选 */
async function loadLogs() {
  loading.value = true
  try {
    const params = {}
    if (filterAction.value) params.action = filterAction.value
    if (filterType.value) params.targetType = filterType.value
    const data = await adminStore.fetchAuditLogs(params)
    logs.value = data || []
  } catch {
    logs.value = []
  } finally {
    loading.value = false
  }
}

onMounted(loadLogs)
</script>

<style scoped>
.filter-bar {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.filter-select {
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 0.9rem;
  background: var(--surface-card);
  color: var(--text-primary);
  min-width: 160px;
}

.action-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 600;
  background: var(--color-accent-light);
  color: var(--accent);
}

.detail-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
