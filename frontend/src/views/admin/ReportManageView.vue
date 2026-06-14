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
                  <button class="action-link" type="button" @click="resolveReport(r)">通过</button>
                  <button class="action-link danger" type="button" @click="dismissReport(r)">驳回</button>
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
import { computed, onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import { useAppStore } from '../../stores/app'
import { useUserStore } from '../../stores/user'
import { formatDate } from '../../utils/format'

const adminStore = useAdminStore()
const appStore = useAppStore()
const isSuperAdmin = computed(() => useUserStore().isSuperAdmin)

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

async function resolveReport(r) {
  const action = chooseResolveAction(r)
  if (!action) return
  const resolutionNote = window.prompt('处理说明（可选）', '') || ''
  await handleReport(r, {
    status: 'resolved',
    action,
    resolution_note: resolutionNote,
  })
}

async function dismissReport(r) {
  const resolutionNote = window.prompt('驳回理由（可选）', '') || ''
  await handleReport(r, {
    status: 'dismissed',
    action: 'mark_only',
    resolution_note: resolutionNote,
  })
}

function chooseResolveAction(r) {
  if (!isSuperAdmin.value) return 'mark_only'
  if (r.post && window.confirm('是否删除被举报帖子？选择“取消”将仅标记为已处理。')) {
    return 'delete_post'
  }
  if (r.comment && window.confirm('是否删除被举报评论？选择“取消”将仅标记为已处理。')) {
    return 'delete_comment'
  }
  return 'mark_only'
}

async function handleReport(r, payload) {
  try {
    await adminStore.handleReport(r.id, payload)
    r.status = payload.status
    appStore.pushToast(payload.status === 'resolved' ? '已处理' : '已驳回', 'success')
  } catch (e) {
    appStore.pushToast(e?.message || '操作失败', 'error')
  }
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
  color: #FFFFFF;
  border-color: var(--accent);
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

</style>
