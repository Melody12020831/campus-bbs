<template>
  <section class="admin-page">
    <div class="page-header">
      <h2>评论管理</h2>
    </div>

    <div class="filter-bar">
      <input v-model="searchQuery" type="text" placeholder="按内容搜索…" @keyup.enter="doFilter" />
      <input v-model="authorQuery" type="text" placeholder="按作者搜索…" @keyup.enter="doFilter" />
      <button class="secondary-button" type="button" @click="doFilter">搜索</button>
      <button v-if="hasFilter" class="secondary-button" type="button" @click="clearFilter">清除</button>
    </div>

    <div v-if="error" class="inline-error">{{ error }}</div>
    <div v-if="loading" class="loading-text">加载中…</div>
    <div v-else-if="!comments.length" class="page-placeholder">暂无评论</div>
    <template v-else>
      <div class="table-wrap panel">
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>内容</th>
              <th>作者</th>
              <th>所属帖子</th>
              <th>状态</th>
              <th>时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in comments" :key="c.id">
              <td>{{ c.id }}</td>
              <td class="body-cell">{{ c.body }}</td>
              <td>{{ c.author?.username || '匿名' }}</td>
              <td class="text-muted">#{{ c.post }} {{ c.post_title }}</td>
              <td>
                <span v-if="c.is_anonymous" class="tag-anon">匿名</span>
                <span v-else class="text-muted">—</span>
              </td>
              <td class="text-muted">{{ formatDate(c.created_at) }}</td>
              <td>
                <button class="action-link danger" type="button" @click="confirmDelete(c)">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <div v-if="deleteTarget" class="modal-backdrop" @click.self="deleteTarget = null">
      <div class="modal-card panel" role="dialog">
        <div class="modal-header">
          <div>
            <p class="modal-eyebrow">删除评论</p>
            <h3>评论 #{{ deleteTarget.id }}</h3>
          </div>
          <button class="icon-button ghost" type="button" @click="deleteTarget = null">×</button>
        </div>
        <div class="modal-body">
          <p>确定要删除这条评论吗？此操作不可撤销。</p>
          <div class="form-actions">
            <button class="secondary-button" type="button" @click="deleteTarget = null">取消</button>
            <button class="primary-button" type="button" style="background:var(--danger)" @click="doDelete">确认删除</button>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import { useAppStore } from '../../stores/app'

const adminStore = useAdminStore()
const appStore = useAppStore()

const comments = ref([])
const loading = ref(false)
const error = ref('')
const searchQuery = ref('')
const authorQuery = ref('')
const deleteTarget = ref(null)

const hasFilter = computed(() => searchQuery.value.trim() || authorQuery.value.trim())

async function loadComments() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (searchQuery.value.trim()) params.search = searchQuery.value.trim()
    if (authorQuery.value.trim()) params.author = authorQuery.value.trim()
    const data = await adminStore.fetchComments(params)
    comments.value = data || []
  } catch (e) {
    error.value = e?.message || '加载失败'
    comments.value = []
  } finally {
    loading.value = false
  }
}

function doFilter() {
  loadComments()
}

function clearFilter() {
  searchQuery.value = ''
  authorQuery.value = ''
  loadComments()
}

function confirmDelete(c) {
  deleteTarget.value = c
}

async function doDelete() {
  if (!deleteTarget.value) return
  try {
    await adminStore.deleteComment(deleteTarget.value.id)
    comments.value = comments.value.filter((c) => c.id !== deleteTarget.value.id)
    appStore.pushToast('评论已删除', 'success')
    deleteTarget.value = null
  } catch (e) {
    appStore.pushToast(e?.message || '删除失败', 'error')
  }
}

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

onMounted(loadComments)
</script>

<style scoped>
.filter-bar {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.filter-bar input {
  max-width: 260px;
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
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.tag-anon {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 4px;
  font-size: 0.7rem;
  font-weight: 600;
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
