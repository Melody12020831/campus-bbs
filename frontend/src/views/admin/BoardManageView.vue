<template>
  <section class="admin-page">
    <div class="page-header">
      <h2>板块管理</h2>
    </div>

    <div v-if="loading" class="loading-text">加载中…</div>
    <div v-else-if="!boards.length" class="page-placeholder">暂无板块</div>
    <template v-else>
      <div class="table-wrap panel">
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>名称</th>
              <th>标识</th>
              <th>描述</th>
              <th>版主</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="b in boards" :key="b.id">
              <td>{{ b.id }}</td>
              <td>{{ b.name }}</td>
              <td><code>{{ b.slug }}</code></td>
              <td class="desc-cell">{{ b.description || '-' }}</td>
              <td>{{ b.moderator?.username || '—' }}</td>
              <td class="action-cell">
                <button class="action-link" type="button" @click="openEdit(b)">编辑</button>
                <button class="action-link" type="button" @click="openModerator(b)">版主</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <div v-if="editBoard" class="modal-backdrop" @click.self="closeEdit">
      <div class="modal-card panel" role="dialog">
        <div class="modal-header">
          <div>
            <p class="modal-eyebrow">编辑板块</p>
            <h3>{{ editBoard.name }}</h3>
          </div>
          <button class="icon-button ghost" type="button" @click="closeEdit">×</button>
        </div>
        <div class="modal-body">
          <form class="password-form" @submit.prevent="submitEdit">
            <label>
              <span>名称</span>
              <input v-model="editForm.name" required />
            </label>
            <label>
              <span>标识 (slug)</span>
              <input v-model="editForm.slug" required />
            </label>
            <label>
              <span>描述</span>
              <textarea v-model="editForm.description" rows="2" />
            </label>
            <label>
              <span>版规</span>
              <textarea v-model="editForm.rules" rows="3" />
            </label>
            <p v-if="editError" class="inline-error">{{ editError }}</p>
            <div class="form-actions">
              <button type="button" class="secondary-button" @click="closeEdit">取消</button>
              <button class="primary-button" type="submit" :disabled="editSubmitting">
                {{ editSubmitting ? '保存中…' : '保存' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <div v-if="modBoard" class="modal-backdrop" @click.self="modBoard = null">
      <div class="modal-card panel" role="dialog">
        <div class="modal-header">
          <div>
            <p class="modal-eyebrow">版主任命</p>
            <h3>{{ modBoard.name }}</h3>
          </div>
          <button class="icon-button ghost" type="button" @click="modBoard = null">×</button>
        </div>
        <div class="modal-body">
          <form class="password-form" @submit.prevent="submitModerator">
            <label>
              <span>当前版主</span>
              <input :value="modBoard.moderator?.username || '无'" disabled />
            </label>
            <label>
              <span>新版主用户名</span>
              <input v-model="modForm.username" type="text" placeholder="输入用户名" />
            </label>
            <p v-if="modError" class="inline-error">{{ modError }}</p>
            <div class="form-actions">
              <button type="button" class="secondary-button" @click="modBoard = null">取消</button>
              <button type="button" class="secondary-button" @click="removeModerator">撤换版主</button>
              <button class="primary-button" type="submit" :disabled="modSubmitting">
                {{ modSubmitting ? '提交中…' : '任命' }}
              </button>
            </div>
          </form>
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

const boards = ref([])
const loading = ref(false)

const editBoard = ref(null)
const editSubmitting = ref(false)
const editError = ref('')
const editForm = reactive({ name: '', slug: '', description: '', rules: '' })

const modBoard = ref(null)
const modSubmitting = ref(false)
const modError = ref('')
const modForm = reactive({ username: '' })

async function loadBoards() {
  loading.value = true
  try {
    const data = await adminStore.fetchBoards()
    boards.value = data || []
  } catch {
    boards.value = []
  } finally {
    loading.value = false
  }
}

function openEdit(b) {
  editBoard.value = b
  editForm.name = b.name
  editForm.slug = b.slug
  editForm.description = b.description || ''
  editForm.rules = b.rules || ''
  editError.value = ''
}

function closeEdit() {
  editBoard.value = null
}

async function submitEdit() {
  if (!editForm.name.trim() || !editForm.slug.trim()) return
  editSubmitting.value = true
  editError.value = ''
  try {
    const data = await adminStore.updateBoard(editBoard.value.slug, {
      name: editForm.name,
      slug: editForm.slug,
      description: editForm.description,
      rules: editForm.rules,
    })
    Object.assign(editBoard.value, data)
    appStore.pushToast('板块已更新', 'success')
    closeEdit()
  } catch (e) {
    editError.value = e?.message || '保存失败'
  } finally {
    editSubmitting.value = false
  }
}

function openModerator(b) {
  modBoard.value = b
  modForm.username = ''
  modError.value = ''
}

async function submitModerator() {
  const username = modForm.username.trim()
  if (!username) return
  modSubmitting.value = true
  modError.value = ''
  try {
    const data = await adminStore.fetchUsers({ search: username })
    const users = data?.results || []
    const matched = users.find((u) => u.username === username)
    if (!matched) {
      modError.value = `未找到用户 "${username}"`
      modSubmitting.value = false
      return
    }
    await adminStore.assignModerator(modBoard.value.slug, matched.id)
    modBoard.value.moderator = { username: matched.username }
    appStore.pushToast(`已任命 ${matched.username} 为版主`, 'success')
    modBoard.value = null
  } catch (e) {
    modError.value = e?.message || '任命失败'
  } finally {
    modSubmitting.value = false
  }
}

async function removeModerator() {
  modSubmitting.value = true
  modError.value = ''
  try {
    await adminStore.removeModerator(modBoard.value.slug)
    modBoard.value.moderator = null
    appStore.pushToast('版主已撤换', 'success')
    modBoard.value = null
  } catch (e) {
    modError.value = e?.message || '撤换失败'
  } finally {
    modSubmitting.value = false
  }
}

onMounted(loadBoards)
</script>

<style scoped>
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

.desc-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

code {
  font-size: 0.85rem;
  background: rgba(0, 0, 0, 0.04);
  padding: 1px 6px;
  border-radius: 4px;
}

.action-cell {
  display: flex;
  gap: 4px;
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
