<template>
  <section class="admin-page">
    <div class="page-header">
      <h2>用户管理</h2>
    </div>

    <div class="search-bar">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="搜索学号、用户名、昵称…"
        @keyup.enter="doSearch"
      />
      <button class="secondary-button" type="button" @click="doSearch">搜索</button>
    </div>

    <div v-if="error" class="inline-error">{{ error }}</div>

    <div v-if="loading" class="loading-text">加载中…</div>
    <div v-else-if="!users.length" class="page-placeholder">暂无用户</div>
    <template v-else>
      <div class="table-wrap panel">
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>学号</th>
              <th>昵称</th>
              <th>邮箱</th>
              <th>院系</th>
              <th>角色</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id">
              <td>{{ u.id }}</td>
              <td>{{ u.username }}</td>
              <td>{{ u.student_id }}</td>
              <td>{{ u.nickname || '-' }}</td>
              <td>{{ u.email }}</td>
              <td>{{ u.department || '-' }}</td>
              <td>
                <span class="role-badge" :class="`role-${u.role}`">{{ roleLabel(u.role) }}</span>
              </td>
              <td>
                <span v-if="u.is_active" class="status-dot active" title="正常" />
                <span v-else class="status-dot inactive" title="封禁" />
              </td>
              <td class="action-cell">
                <select class="role-select" @change="onRoleChange(u, $event)" :value="u.role">
                  <option value="user">设为用户</option>
                  <option value="moderator">设为版主</option>
                  <option value="admin">设为管理员</option>
                </select>
                <button class="action-link" type="button" @click="openBanDialog(u)">封禁</button>
                <button class="action-link" type="button" @click="openBanHistory(u)">记录</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="totalPages > 1" class="pagination">
        <button :disabled="page <= 1" @click="goPage(page - 1)">上一页</button>
        <span class="page-info">第 {{ page }} / {{ totalPages }} 页（共 {{ totalCount }} 条）</span>
        <button :disabled="page >= totalPages" @click="goPage(page + 1)">下一页</button>
      </div>
    </template>

    <div v-if="banDialogUser" class="modal-backdrop" @click.self="banDialogUser = null">
      <div class="modal-card panel" role="dialog">
        <div class="modal-header">
          <div>
            <p class="modal-eyebrow">封禁用户</p>
            <h3>{{ banDialogUser.username }}（{{ banDialogUser.student_id }}）</h3>
          </div>
          <button class="icon-button ghost" type="button" @click="banDialogUser = null">×</button>
        </div>
        <div class="modal-body">
          <form class="password-form" @submit.prevent="submitBan">
            <label>
              <span>封禁原因</span>
              <textarea v-model="banForm.reason" rows="3" required placeholder="请输入封禁原因" />
            </label>
            <label>
              <span>过期时间</span>
              <input v-model="banForm.expiresAt" type="datetime-local" required />
            </label>
            <p v-if="banError" class="inline-error">{{ banError }}</p>
            <div class="form-actions">
              <button type="button" class="secondary-button" @click="banDialogUser = null">取消</button>
              <button class="primary-button" type="submit" :disabled="banSubmitting">
                {{ banSubmitting ? '提交中…' : '确认封禁' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <div v-if="historyUser" class="modal-backdrop" @click.self="historyUser = null">
      <div class="modal-card panel" role="dialog">
        <div class="modal-header">
          <div>
            <p class="modal-eyebrow">封禁历史</p>
            <h3>{{ historyUser.username }}（{{ historyUser.student_id }}）</h3>
          </div>
          <button class="icon-button ghost" type="button" @click="historyUser = null">×</button>
        </div>
        <div class="modal-body">
          <div v-if="historyLoading" class="loading-text">加载中…</div>
          <div v-else-if="!historyRecords.length" class="page-placeholder">无封禁记录</div>
          <div v-else class="history-list">
            <div v-for="r in historyRecords" :key="r.id" class="history-item" :class="{ 'is-active': r.is_active }">
              <div class="history-head">
                <span class="history-status">{{ r.is_active ? '生效中' : '已解禁' }}</span>
                <span class="history-date">{{ formatDate(r.created_at) }}</span>
              </div>
              <div class="history-reason">{{ r.reason }}</div>
              <div class="history-meta">
                <span v-if="r.moderator">执行人：{{ r.moderator.username }}</span>
                <span>过期：{{ formatDate(r.expires_at) }}</span>
              </div>
              <button
                v-if="r.is_active"
                class="action-link"
                type="button"
                @click="handleUnban(r)"
              >
                解禁
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import { useAppStore } from '../../stores/app'

const adminStore = useAdminStore()
const appStore = useAppStore()

const users = ref([])
const page = ref(1)
const totalCount = ref(0)
const totalPages = ref(0)
const loading = ref(false)
const error = ref('')
const searchQuery = ref('')

const banDialogUser = ref(null)
const banSubmitting = ref(false)
const banError = ref('')
const banForm = reactive({ reason: '', expiresAt: '' })

const historyUser = ref(null)
const historyRecords = ref([])
const historyLoading = ref(false)

const PAGE_SIZE = 20

function roleLabel(role) {
  return { user: '用户', moderator: '版主', admin: '管理员' }[role] || role
}

async function loadUsers() {
  loading.value = true
  error.value = ''
  try {
    const data = await adminStore.fetchUsers({ page: page.value, search: searchQuery.value.trim() })
    users.value = data.results || []
    totalCount.value = data.count || 0
    totalPages.value = Math.ceil(totalCount.value / PAGE_SIZE) || 1
  } catch (e) {
    error.value = e?.message || '加载用户列表失败'
    users.value = []
  } finally {
    loading.value = false
  }
}

function doSearch() {
  page.value = 1
  loadUsers()
}

function goPage(p) {
  page.value = p
  loadUsers()
}

async function onRoleChange(u, event) {
  const role = event.target.value
  try {
    await adminStore.changeUserRole(u.id, role)
    u.role = role
    appStore.pushToast(`已变更 ${u.username} 角色为 ${roleLabel(role)}`, 'success')
  } catch (e) {
    appStore.pushToast(e?.message || '角色变更失败', 'error')
    event.target.value = u.role
  }
}

function openBanDialog(u) {
  banDialogUser.value = u
  banForm.reason = ''
  banForm.expiresAt = ''
  banError.value = ''
}

async function submitBan() {
  if (!banForm.reason.trim() || !banForm.expiresAt) return
  banSubmitting.value = true
  banError.value = ''
  try {
    const expiresAt = new Date(banForm.expiresAt).toISOString()
    await adminStore.banUser(banDialogUser.value.id, { reason: banForm.reason, expires_at: expiresAt })
    appStore.pushToast(`已封禁 ${banDialogUser.value.username}`, 'success')
    banDialogUser.value = null
  } catch (e) {
    banError.value = e?.message || '封禁失败'
  } finally {
    banSubmitting.value = false
  }
}

async function openBanHistory(u) {
  historyUser.value = u
  historyRecords.value = []
  historyLoading.value = true
  try {
    const data = await adminStore.fetchBanHistory(u.id)
    historyRecords.value = data?.results || data || []
  } catch {
    historyRecords.value = []
  } finally {
    historyLoading.value = false
  }
}

async function handleUnban(record) {
  try {
    await adminStore.unbanUser(record.id)
    record.is_active = false
    appStore.pushToast('已解禁', 'success')
  } catch (e) {
    appStore.pushToast(e?.message || '解禁失败', 'error')
  }
}

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

onMounted(loadUsers)
</script>

<style scoped>
.search-bar {
  display: flex;
  gap: 10px;
}

.search-bar input {
  flex: 1;
  max-width: 360px;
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

.role-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 600;
}

.role-user {
  background: rgba(107, 114, 128, 0.12);
  color: var(--text-secondary);
}

.role-moderator {
  background: rgba(37, 99, 235, 0.1);
  color: var(--accent);
}

.role-admin {
  background: rgba(245, 158, 11, 0.12);
  color: var(--warning);
}

.status-dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.status-dot.active {
  background: var(--success);
}

.status-dot.inactive {
  background: var(--danger);
}

.action-cell {
  display: flex;
  gap: 6px;
  align-items: center;
}

.role-select {
  font-size: 0.8rem;
  padding: 4px 6px;
  border-radius: 6px;
  border: 1px solid var(--border);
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

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  padding: 8px 0;
}

.pagination button {
  border: 1px solid var(--border);
  background: var(--surface-card);
  padding: 6px 14px;
  border-radius: 8px;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.15s ease;
}

.pagination button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pagination button:hover:not(:disabled) {
  border-color: var(--accent);
  color: var(--accent);
}

.page-info {
  font-size: 0.85rem;
  color: var(--text-secondary);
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

.history-list {
  display: grid;
  gap: 12px;
  max-height: 400px;
  overflow-y: auto;
}

.history-item {
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  display: grid;
  gap: 6px;
}

.history-item.is-active {
  border-color: rgba(220, 38, 38, 0.3);
  background: rgba(220, 38, 38, 0.02);
}

.history-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.history-status {
  font-weight: 600;
  font-size: 0.85rem;
  color: var(--danger);
}

.history-item:not(.is-active) .history-status {
  color: var(--success);
}

.history-date {
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.history-reason {
  font-size: 0.9rem;
}

.history-meta {
  display: flex;
  gap: 16px;
  font-size: 0.8rem;
  color: var(--text-secondary);
}
</style>
