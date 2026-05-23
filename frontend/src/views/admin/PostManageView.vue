<template>
  <section class="admin-page">
    <div class="page-header">
      <h2>帖子管理</h2>
    </div>

    <div class="search-bar">
      <input v-model="searchQuery" type="text" placeholder="按标题搜索…" @keyup.enter="loadPosts" />
      <button class="secondary-button" type="button" @click="loadPosts">搜索</button>
    </div>

    <div v-if="error" class="inline-error">{{ error }}</div>
    <div v-if="loading" class="loading-text">加载中…</div>
    <div v-else-if="!posts.length" class="page-placeholder">暂无帖子</div>
    <template v-else>
      <div class="table-wrap panel">
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>标题</th>
              <th>作者</th>
              <th>板块</th>
              <th>状态</th>
              <th>浏览</th>
              <th>评论</th>
              <th>时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in posts" :key="p.id">
              <td>{{ p.id }}</td>
              <td class="title-cell">
                {{ p.title }}
                <span v-if="p.is_anonymous" class="tag-anon">匿名</span>
                <span v-if="p.is_draft" class="tag-draft">草稿</span>
              </td>
              <td>{{ p.author?.username || '匿名' }}</td>
              <td>{{ p.board_name || p.board }}</td>
              <td>
                <span v-if="p.is_pinned" class="tag-pin">置顶</span>
                <span v-if="p.is_featured" class="tag-feature">加精</span>
                <span v-if="!p.is_pinned && !p.is_featured" class="text-muted">—</span>
              </td>
              <td>{{ p.view_count }}</td>
              <td>{{ p.comment_count }}</td>
              <td class="text-muted">{{ formatDate(p.created_at) }}</td>
              <td class="action-cell">
                <button class="action-link" type="button" @click="togglePin(p)">
                  {{ p.is_pinned ? '取消置顶' : '置顶' }}
                </button>
                <button class="action-link" type="button" @click="toggleFeature(p)">
                  {{ p.is_featured ? '取消加精' : '加精' }}
                </button>
                <button class="action-link danger" type="button" @click="confirmDelete(p)">删除</button>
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
            <p class="modal-eyebrow">删除帖子</p>
            <h3>{{ deleteTarget.title }}</h3>
          </div>
          <button class="icon-button ghost" type="button" @click="deleteTarget = null">×</button>
        </div>
        <div class="modal-body">
          <p>确定要删除这篇帖子吗？此操作不可撤销。</p>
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
import { onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import { useAppStore } from '../../stores/app'

const adminStore = useAdminStore()
const appStore = useAppStore()

const posts = ref([])
const loading = ref(false)
const error = ref('')
const searchQuery = ref('')
const deleteTarget = ref(null)

async function loadPosts() {
  loading.value = true
  error.value = ''
  try {
    const data = await adminStore.fetchPosts({ search: searchQuery.value.trim() })
    posts.value = data || []
  } catch (e) {
    error.value = e?.message || '加载失败'
    posts.value = []
  } finally {
    loading.value = false
  }
}

async function togglePin(p) {
  try {
    await adminStore.togglePin(p.id, !p.is_pinned)
    p.is_pinned = !p.is_pinned
    appStore.pushToast(p.is_pinned ? '已置顶' : '已取消置顶', 'success')
  } catch (e) {
    appStore.pushToast(e?.message || '操作失败', 'error')
  }
}

async function toggleFeature(p) {
  try {
    await adminStore.toggleFeature(p.id, !p.is_featured)
    p.is_featured = !p.is_featured
    appStore.pushToast(p.is_featured ? '已加精' : '已取消加精', 'success')
  } catch (e) {
    appStore.pushToast(e?.message || '操作失败', 'error')
  }
}

function confirmDelete(p) {
  deleteTarget.value = p
}

async function doDelete() {
  if (!deleteTarget.value) return
  try {
    await adminStore.deletePost(deleteTarget.value.id)
    posts.value = posts.value.filter((p) => p.id !== deleteTarget.value.id)
    appStore.pushToast('帖子已删除', 'success')
    deleteTarget.value = null
  } catch (e) {
    appStore.pushToast(e?.message || '删除失败', 'error')
  }
}

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

onMounted(loadPosts)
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

.title-cell {
  max-width: 260px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.tag-anon,
.tag-draft,
.tag-pin,
.tag-feature {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 4px;
  font-size: 0.7rem;
  font-weight: 600;
  margin-left: 4px;
  vertical-align: middle;
}

.tag-anon {
  background: rgba(107, 114, 128, 0.1);
  color: var(--text-secondary);
}

.tag-draft {
  background: rgba(245, 158, 11, 0.12);
  color: var(--warning);
}

.tag-pin {
  background: rgba(37, 99, 235, 0.1);
  color: var(--accent);
}

.tag-feature {
  background: rgba(22, 163, 74, 0.1);
  color: var(--success);
}

.text-muted {
  color: var(--text-secondary);
}

.action-cell {
  display: flex;
  gap: 4px;
  flex-wrap: nowrap;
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
  white-space: nowrap;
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
