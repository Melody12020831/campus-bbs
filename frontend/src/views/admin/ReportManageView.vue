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
                  <button class="action-link" type="button" @click="openActionDialog('resolve', r)">通过</button>
                  <button class="action-link danger" type="button" @click="openActionDialog('dismiss', r)">驳回</button>
                </template>
                <span v-else class="text-muted">—</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <teleport to="body">
      <div v-if="dialog.open" class="dialog-backdrop" @click.self="cancelAction">
        <form class="dialog" @submit.prevent="confirmAction">
          <header class="dialog-header">
            <h2>{{ dialog.mode === 'resolve' ? '通过举报' : '驳回举报' }}</h2>
            <button type="button" class="close-button" @click="cancelAction">关闭</button>
          </header>

          <div class="dialog-body">
            <p class="dialog-desc">
              举报人：{{ dialog.report?.reporter_name }}
              <br />
              原因：{{ dialog.report?.reason }}
            </p>

            <div v-if="dialog.mode === 'resolve'" class="action-options">
              <label class="option-row">
                <input type="radio" v-model="dialog.action" value="mark_only" />
                <span>仅标记为已处理</span>
              </label>
              <label v-if="dialog.report?.post" class="option-row">
                <input type="radio" v-model="dialog.action" value="delete_post" :disabled="!isSuperAdmin" />
                <span>删除帖子</span>
              </label>
              <label v-if="dialog.report?.comment" class="option-row">
                <input type="radio" v-model="dialog.action" value="delete_comment" :disabled="!isSuperAdmin" />
                <span>删除评论</span>
              </label>
            </div>

            <textarea
              v-model="dialog.note"
              class="note-textarea"
              rows="3"
              :placeholder="dialog.mode === 'resolve' ? '处理说明（可选）' : '驳回理由（可选）'"
            ></textarea>

            <p v-if="dialog.error" class="dialog-error">{{ dialog.error }}</p>
          </div>

          <footer class="dialog-footer">
            <button type="button" class="secondary-button" @click="cancelAction" :disabled="dialog.submitting">
              取消
            </button>
            <button type="submit" class="primary-button" :disabled="dialog.submitting">
              {{ dialog.submitting ? '提交中…' : '确认' }}
            </button>
          </footer>
        </form>
      </div>
    </teleport>
  </section>
</template>

/**
 * 后台举报管理：查看和处理用户举报
 */
<script setup>
/** Report management: review, action, and resolve user reports. */
import { computed, onMounted, reactive, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import { useAppStore } from '../../stores/app'
import { useUserStore } from '../../stores/user'
import { formatDate } from '../../utils/format'

const userStore = useUserStore()
const adminStore = useAdminStore()
const appStore = useAppStore()
const isSuperAdmin = computed(() => userStore.isSuperAdmin)

const reports = ref([])
const loading = ref(false)
const error = ref('')
const activeStatus = ref('')

const dialog = reactive({
  open: false,
  mode: '',
  report: null,
  action: 'mark_only',
  note: '',
  submitting: false,
  error: '',
})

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

/** 加载举报列表，支持状态筛选 */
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

/** 切换举报状态筛选标签 */
function switchStatus(status) {
  activeStatus.value = status
  loadReports()
}

/** 打开处理/驳回操作对话框 */
function openActionDialog(mode, r) {
  dialog.open = true
  dialog.mode = mode
  dialog.report = r
  dialog.action = mode === 'resolve' && isSuperAdmin.value
    ? (r.post ? 'delete_post' : 'delete_comment')
    : 'mark_only'
  dialog.note = ''
  dialog.submitting = false
  dialog.error = ''
}

/** 取消操作 */
function cancelAction() {
  dialog.open = false
}

/** 确认执行举报处理 */
async function confirmAction() {
  dialog.submitting = true
  dialog.error = ''

  try {
    const payload = {
      status: dialog.mode === 'resolve' ? 'resolved' : 'dismissed',
      action: dialog.action,
      resolution_note: dialog.note,
    }
    await adminStore.handleReport(dialog.report.id, payload)
    dialog.report.status = payload.status
    dialog.open = false
    appStore.pushToast(payload.status === 'resolved' ? '已处理' : '已驳回', 'success')
  } catch (e) {
    dialog.error = e?.message || '操作失败'
    appStore.pushToast(dialog.error, 'error')
  } finally {
    dialog.submitting = false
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

.dialog-backdrop {
  align-items: center;
  background: rgba(26, 26, 26, 0.24);
  display: flex;
  inset: 0;
  justify-content: center;
  padding: var(--space-4);
  position: fixed;
  z-index: 1000;
}

.dialog {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  color: var(--color-text-primary);
  max-width: 440px;
  overflow: hidden;
  width: 100%;
}

.dialog-header {
  align-items: center;
  border-bottom: 1px solid var(--color-border-light);
  display: flex;
  justify-content: space-between;
  padding: var(--space-4);
}

.dialog-header h2 {
  font-size: var(--text-lg);
  margin: 0;
}

.close-button {
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-size: var(--text-sm);
  font-weight: 600;
}

.dialog-body {
  padding: var(--space-4);
}

.dialog-desc {
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
  margin: 0 0 var(--space-4);
  line-height: var(--leading-normal);
}

.action-options {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
}

.option-row {
  align-items: center;
  cursor: pointer;
  display: flex;
  font-size: var(--text-sm);
  gap: var(--space-2);
}

.option-row input[type="radio"] {
  accent-color: var(--color-accent);
}

.note-textarea {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-primary);
  display: block;
  line-height: var(--leading-normal);
  padding: var(--space-3);
  resize: vertical;
  width: 100%;
}

.dialog-error {
  color: var(--color-danger);
  font-size: var(--text-sm);
  margin: var(--space-3) 0 0;
}

.dialog-footer {
  align-items: center;
  border-top: 1px solid var(--color-border-light);
  display: flex;
  gap: var(--space-3);
  justify-content: flex-end;
  padding: var(--space-4);
}

.secondary-button,
.primary-button {
  border-radius: var(--radius-full);
  cursor: pointer;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
  padding: 7px var(--space-4);
}

.secondary-button {
  background: transparent;
  border: 1px solid var(--color-border);
  color: var(--color-text-secondary);
}

.primary-button {
  background: var(--color-accent);
  border: 1px solid var(--color-accent);
  color: #FFFFFF;
}

.primary-button:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

</style>
