<template>
  <section class="admin-page">
    <div class="page-header">
      <h2>举报管理</h2>
    </div>

    <div class="filter-bar">
      <button
        v-for="tab in statusTabs"
        :key="tab.value"
        class="tab-btn"
        :class="{ 'is-active': activeStatus === tab.value }"
        @click="switchStatus(tab.value)"
      >
        {{ tab.label }}
      </button>
    </div>

    <div v-if="error" class="inline-error">{{ error }}</div>
    <div v-if="loading" class="loading-text">加载中…</div>
    <div v-else-if="!reports.length" class="page-placeholder">暂无举报</div>
    <template v-else>
      <div class="table-wrap panel">
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>举报人</th>
              <th>举报内容</th>
              <th>原因</th>
              <th>状态</th>
              <th>时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in reports" :key="r.id">
              <td>{{ r.id }}</td>
              <td>{{ r.reporter_name }}</td>
              <td class="body-cell">
                <template v-if="r.post">帖子：{{ r.post_title }}</template>
                <template v-else-if="r.comment">评论 #{{ r.comment }}</template>
                <span v-else class="text-muted">—</span>
              </td>
              <td class="body-cell">{{ r.reason }}</td>
              <td>
                <span class="status-badge" :class="`status-${r.status}`">
                  {{ statusLabels[r.status] || r.status }}
                </span>
              </td>
              <td class="text-muted">{{ formatDate(r.created_at) }}</td>
              <td>
                <template v-if="r.status === 'pending'">
                  <button class="action-link" type="button" @click="handleReport(r, 'resolved')">通过</button>
                  <button class="action-link danger" type="button" @click="handleReport(r, 'dismissed')">驳回</button>
                </template>
                <span v-else class="text-muted">—</span>
              </td>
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
import { useAppStore } from '../../stores/app'

const adminStore = useAdminStore()
const appStore = useAppStore()

const reports = ref([])
const loading = ref(false)
const error = ref('')
const activeStatus = ref('')

const statusTabs = [
  { value: '', label: '全部' },
  { value: 'pending', label: '待处理' },
  { value: 'resolved', label: '已处理' },
  { value: 'dismissed', label: '已驳回' },
]

const statusLabels = {
  pending: '待处理',
  resolved: '已处理',
  dismissed: '已驳回',
}

async function loadReports() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (activeStatus.value) params.status = activeStatus.value
    const data = await adminStore.fetchReports(params)
    reports.value = data || []
  } catch (e) {
    error.value = e?.message || '加载失败'
    reports.value = []
  } finally {
    loading.value = false
  }
}

function switchStatus(status) {
  activeStatus.value = status
  loadReports()
}

async function handleReport(r, status) {
  try {
    await adminStore.handleReport(r.id, status)
    r.status = status
    appStore.pushToast(status === 'resolved' ? '已处理' : '已驳回', 'success')
  } catch (e) {
    appStore.pushToast(e?.message || '操作失败', 'error')
  }
}

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

onMounted(loadReports)
</script>

<style scoped>
.filter-bar {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.tab-btn {
  border: 1px solid var(--border);
  background: var(--surface-card);
  padding: 8px 16px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s ease;
  color: var(--text-primary);
}

.tab-btn:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.tab-btn.is-active {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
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

.body-cell {
  max-width: 240px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 600;
}

.status-pending {
  background: rgba(245, 158, 11, 0.12);
  color: var(--warning);
}

.status-resolved {
  background: rgba(22, 163, 74, 0.1);
  color: var(--success);
}

.status-dismissed {
  background: rgba(107, 114, 128, 0.1);
  color: var(--text-secondary);
}

.text-muted {
  color: var(--text-secondary);
}

.action-link {
  border: 0;
  background: transparent;
  color: var(--accent);
  font-size: 0.82rem;
  font-weight: 500;
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 4px;
  transition: background 0.15s ease;
}

.action-link:hover {
  background: rgba(37, 99, 235, 0.08);
}

.action-link.danger {
  color: var(--danger);
}

.action-link.danger:hover {
  background: rgba(220, 38, 38, 0.08);
}

.inline-error {
  padding: 10px 14px;
  border-radius: 8px;
  background: rgba(220, 38, 38, 0.06);
  border: 1px solid rgba(220, 38, 38, 0.2);
  color: var(--danger);
  font-size: 0.9rem;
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
