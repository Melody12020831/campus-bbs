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

<script setup>
import { onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'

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

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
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

.table-wrap {
  padding: 0;
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}

.data-table th {
  font-weight: 600;
  color: var(--text-secondary);
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.data-table tbody tr:hover {
  background: rgba(37, 99, 235, 0.03);
}

.action-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 600;
  background: rgba(37, 99, 235, 0.1);
  color: var(--accent);
}

.detail-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.text-muted {
  color: var(--text-secondary);
}

.loading-text {
  color: var(--text-secondary);
  padding: 20px;
  text-align: center;
}

.page-placeholder {
  color: var(--text-secondary);
  padding: 40px 20px;
  text-align: center;
  border: 2px dashed var(--border);
  border-radius: 12px;
  background: var(--surface-card);
}
</style>
