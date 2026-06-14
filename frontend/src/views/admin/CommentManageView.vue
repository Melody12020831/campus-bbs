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
                <button v-if="isSuperAdmin" class="action-link danger" type="button" @click="confirmDelete(c)">删除</button>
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
import { useUserStore } from '../../stores/user'
import { formatDate } from '../../utils/format'

const adminStore = useAdminStore()
const appStore = useAppStore()
const isSuperAdmin = computed(() => useUserStore().isSuperAdmin)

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
    appStore.pushToast('评论已删除', 'success')
    deleteTarget.value = null
    await loadComments()
  } catch (e) {
    appStore.pushToast(e?.message || '删除失败', 'error')
  }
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

.body-cell {
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
