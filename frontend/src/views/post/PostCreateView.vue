<template>
  <section class="post-editor-page">
    <header class="editor-header panel">
      <div class="editor-header-content">
        <p class="panel-kicker">{{ isEditMode ? 'Edit Post' : 'New Post' }}</p>
        <h1>{{ isEditMode ? '编辑帖子' : '发布新帖' }}</h1>
        <p class="editor-desc">在合适的板块分享你的想法、问题或发现</p>
      </div>
      <button class="secondary-button back-btn" type="button" @click="goBack">
        ← 返回
      </button>
    </header>

    <div v-if="initialLoading" class="editor-empty panel">
      <div class="loading-spinner"></div>
      <span class="loading-text">正在加载…</span>
    </div>

    <form v-else class="editor-grid" @submit.prevent="handlePublish">
      <div class="editor-main">
        <!-- Board selector -->
        <div class="field-card panel">
          <label class="field-label">选择板块</label>
          <select v-model="form.board_id" required>
            <option value="" disabled hidden>— 请选择发帖板块 —</option>
            <option v-for="board in boards" :key="board.id" :value="board.id">
              {{ board.name }}{{ board.description ? ` — ${board.description}` : '' }}
            </option>
          </select>
          <p v-if="!boards.length" class="field-hint-warn">
            暂无可用板块，请联系管理员在后台创建板块
          </p>
        </div>

        <!-- Title -->
        <div class="field-card panel">
          <label class="field-label">帖子标题</label>
          <input
            v-model="form.title"
            type="text"
            placeholder="请输入一个简洁有力的标题"
            required
            maxlength="100"
          />
          <div class="field-footer">
            <span class="char-count" :class="{ warn: form.title.length > 80 }">
              {{ form.title.length }} / 100
            </span>
          </div>
        </div>

        <!-- Markdown Editor -->
        <div class="field-card panel body-card">
          <label class="field-label">帖子正文</label>
          <MdEditor
            ref="editorRef"
            v-model="form.body"
            :language="'zh-CN'"
            :theme="editorTheme"
            :preview="true"
            :toolbars="toolbars"
            :show-code-row-number="true"
            placeholder="在这里写下你的想法…支持 Markdown 语法"
            @on-upload-img="handleEditorUpload"
          >
            <template #defToolbars>
              <DropdownToolbar title="字体颜色" :visible="colorPickerVisible" @on-change="colorPickerVisible = $event">
                <template #trigger>
                  <span class="color-trigger" :style="{ borderBottomColor: currentColor }">A</span>
                </template>
                <template #overlay>
                  <div class="color-panel">
                    <div class="color-grid">
                      <button
                        v-for="c in colorList"
                        :key="c"
                        type="button"
                        class="color-swatch"
                        :class="{ active: currentColor === c }"
                        :style="{ background: c }"
                        :title="c"
                        @click="applyColor(c)"
                      ></button>
                    </div>
                  </div>
                </template>
              </DropdownToolbar>
            </template>
          </MdEditor>
        </div>
      </div>

      <!-- Sidebar -->
      <aside class="editor-sidebar">
        <div class="sidebar-card panel">
          <h3>发布选项</h3>

          <label class="toggle-row">
            <div class="toggle-info">
              <strong>匿名发帖</strong>
              <small>其他人将无法看到你的身份</small>
            </div>
            <button
              type="button"
              class="toggle-switch"
              :class="{ on: form.is_anonymous }"
              @click="form.is_anonymous = !form.is_anonymous"
            >
              <span class="toggle-thumb"></span>
            </button>
          </label>

          <div class="sidebar-sep"></div>

          <div class="sidebar-actions">
            <button
              type="button"
              class="secondary-button full-w"
              :disabled="submitting"
              @click="handleSaveDraft"
            >
              保存草稿
            </button>
            <button
              type="submit"
              class="primary-button full-w"
              :disabled="submitting || !canPublish"
            >
              {{ isEditMode ? '更新帖子' : '发布帖子' }}
            </button>
          </div>
        </div>

        <div class="sidebar-card panel tips-box">
          <h3>发帖提示</h3>
          <ul>
            <li>选择合适的板块，让更多人看到</li>
            <li>标题简洁明了，内容详实</li>
            <li>编辑器支持图片上传、表格、代码块等</li>
            <li>右侧可实时预览排版效果</li>
            <li>发布后 30 分钟内可编辑</li>
          </ul>
        </div>
      </aside>
    </form>
  </section>
</template>

/**
 * 发帖页面：选择版块、填写标题和内容、上传图片
 */
<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { MdEditor, DropdownToolbar } from 'md-editor-v3'
import 'md-editor-v3/lib/style.css'
import { createPost, fetchBoards, fetchPost, updatePost, uploadImage } from '../../api/post'
import { useAppStore } from '../../stores/app'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()

const isEditMode = computed(() => Boolean(route.params.id))
const boards = ref([])
const initialLoading = ref(true)
const submitting = ref(false)
const editorRef = ref(null)
const editorTheme = ref('dark')
const colorPickerVisible = ref(false)
const currentColor = ref('#ffffff')

const colorList = [
  '#000000', '#434343', '#666666', '#999999', '#b7b7b7', '#cccccc', '#d9d9d9', '#ffffff',
  '#e03e2d', '#ff6900', '#fcb900', '#7bdcb5', '#00d084', '#8ed1fc', '#0693e3', '#9b51e0',
  '#f44336', '#e91e63', '#9c27b0', '#673ab7', '#3f51b5', '#2196f3', '#03a9f4', '#00bcd4',
  '#009688', '#4caf50', '#8bc34a', '#cddc39', '#ffeb3b', '#ffc107', '#ff9800', '#ff5722',
]

const toolbars = [
  'bold', 'underline', 'italic', 'strikeThrough',
  '-',
  'title', 'sub', 'sup', 'quote',
  '-',
  'unorderedList', 'orderedList', 'task',
  '-',
  'codeRow', 'code',
  '-',
  'link', 'image', 'table',
  '-',
  0,
  '-',
  'revoke', 'next',
  '=',
  'pageFullscreen', 'preview', 'catalog',
]

/** 向 Markdown 编辑器中插入带颜色的文本 */
function applyColor(color) {
  currentColor.value = color
  colorPickerVisible.value = false
  const editor = editorRef.value
  if (!editor) return
  editor.insert((selected) => {
    return {
      targetValue: `<font color="${color}">${selected || '文本'}</font>`,
      select: !selected,
      deviationStart: 0,
      deviationEnd: 0,
    }
  })
}

const form = reactive({
  board_id: '',
  title: '',
  body: '',
  is_anonymous: false,
  is_draft: false,
})

const canPublish = computed(() =>
  form.board_id && form.title.trim().length >= 2 && form.body.trim().length >= 1,
)

onMounted(async () => {
  try {
    const boardData = await fetchBoards()
    boards.value = Array.isArray(boardData) ? boardData : boardData?.results || []

    if (isEditMode.value) {
      const post = await fetchPost(route.params.id)
      form.board_id = post.board?.id || ''
      form.title = post.title || ''
      form.body = post.body || ''
      form.is_anonymous = post.is_anonymous || false
      form.is_draft = post.is_draft || false
    } else if (route.query.board) {
      form.board_id = Number(route.query.board) || ''
    }
  } catch (err) {
    appStore.pushToast(err?.message || '加载失败', 'error')
  } finally {
    initialLoading.value = false
  }
})

async function handleEditorUpload(files, callback) {
  const urls = []
  for (const file of files) {
    if (file.size > 10 * 1024 * 1024) {
      appStore.pushToast(`${file.name} 超过 10MB 限制`, 'error')
      continue
    }
    try {
      const data = await uploadImage(file)
      const url = data?.url || data
      urls.push(url)
    } catch (err) {
      appStore.pushToast(err?.message || `${file.name} 上传失败`, 'error')
    }
  }
  callback(urls)
}

async function submitPost(isDraft) {
  submitting.value = true
  try {
    const payload = {
      board_id: form.board_id,
      title: form.title.trim(),
      body: form.body,
      is_anonymous: form.is_anonymous,
      is_draft: isDraft,
    }

    if (isEditMode.value) {
      await updatePost(route.params.id, payload)
      appStore.pushToast('帖子更新成功', 'success')
    } else {
      await createPost(payload)
      appStore.pushToast(isDraft ? '草稿已保存' : '帖子发布成功', 'success')
    }

    if (isDraft) {
      router.push({ name: 'profile', query: { tab: 'drafts' } })
    } else {
      router.push({ name: 'home' })
    }
  } catch (err) {
    appStore.pushToast(err?.message || '操作失败', 'error')
  } finally {
    submitting.value = false
  }
}

function handlePublish() {
  submitPost(false)
}

function handleSaveDraft() {
  submitPost(true)
}

function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push({ name: 'home' })
  }
}
</script>

<style scoped>
.post-editor-page {
  display: grid;
  gap: var(--space-8);
  max-width: 1120px;
  margin: 0 auto;
}

.editor-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-10);
  gap: var(--space-8);
  background: var(--color-bg);
  border-color: var(--color-divider);
}

.editor-header h1 {
  margin: 0 0 6px;
  font-size: var(--text-2xl);
  font-weight: 400;
  letter-spacing: 2px;
  text-transform: uppercase;
}

.editor-desc {
  margin: 0;
  color: var(--color-text-secondary);
}

.back-btn {
  flex-shrink: 0;
}

.editor-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  min-height: 300px;
  padding: 40px;
}

.editor-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: var(--space-5);
  align-items: start;
}

.editor-main {
  display: grid;
  gap: var(--space-4);
}

.field-card {
  padding: var(--space-6);
  display: grid;
  gap: 12px;
  background: var(--color-surface);
}

.field-label {
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 0.95rem;
  letter-spacing: 1.6px;
  color: var(--color-text-primary);
  text-transform: uppercase;
}

.field-footer {
  display: flex;
  justify-content: flex-end;
}

.field-hint-warn {
  margin: 0;
  font-size: 0.85rem;
  color: var(--color-warm);
}

.char-count {
  font-size: 0.8rem;
  color: var(--color-text-secondary);
  transition: color 0.2s;
}

.char-count.warn {
  color: var(--color-warm);
}

/* Markdown editor card */
.body-card {
  gap: 12px;
}

.body-card :deep(.md-editor) {
  --md-bk-color: var(--color-surface);
  --md-color: var(--color-text-primary);
  --md-border-color: var(--color-border);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  min-height: 500px;
}

.body-card :deep(.md-editor-toolbar-wrapper) {
  border-radius: var(--radius-lg) var(--radius-lg) 0 0;
}

.body-card :deep(.md-editor-content) {
  border-radius: 0 0 var(--radius-lg) var(--radius-lg);
}

/* Sidebar */
.editor-sidebar {
  position: sticky;
  top: 100px;
  display: grid;
  gap: var(--space-4);
}

.sidebar-card {
  padding: var(--space-6);
  display: grid;
  gap: 16px;
  background: var(--color-surface);
}

.sidebar-card h3 {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 400;
  letter-spacing: 1.5px;
  text-transform: uppercase;
}

.toggle-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  cursor: pointer;
}

.toggle-info {
  display: grid;
  gap: 2px;
}

.toggle-info strong {
  font-size: 0.95rem;
  font-weight: 400;
}

.toggle-info small {
  color: var(--color-text-secondary);
  font-size: 0.82rem;
}

.toggle-switch {
  position: relative;
  width: 48px;
  height: 28px;
  border: none;
  border-radius: 14px;
  background: var(--color-border);
  cursor: pointer;
  transition: background 0.25s ease;
  flex-shrink: 0;
  padding: 0;
}

.toggle-switch.on {
  background: var(--color-accent);
}

.toggle-thumb {
  position: absolute;
  top: 3px;
  left: 3px;
  width: 22px;
  height: 22px;
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  background: var(--color-bg);
  box-shadow: none;
  transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

.toggle-switch.on .toggle-thumb {
  transform: translateX(20px);
}

.sidebar-sep {
  height: 1px;
  background: var(--color-border);
}

.sidebar-actions {
  display: grid;
  gap: 10px;
}

.full-w {
  width: 100%;
}

.tips-box ul {
  margin: 0;
  padding-left: 18px;
  display: grid;
  gap: 8px;
}

.tips-box li {
  color: var(--color-text-secondary);
  font-size: 0.88rem;
  line-height: 1.5;
}

/* Color picker */
.color-trigger {
  font-weight: 800;
  font-size: 1rem;
  line-height: 1;
  border-bottom: 3px solid var(--color-accent);
  padding-bottom: 1px;
}

.color-panel {
  padding: 10px;
  width: 240px;
}

.color-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 4px;
}

.color-swatch {
  width: 24px;
  height: 24px;
  border: 2px solid transparent;
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: all 0.15s ease;
  padding: 0;
}

.color-swatch:hover {
  transform: scale(1.2);
  border-color: var(--color-accent);
  z-index: 1;
}

.color-swatch.active {
  border-color: var(--color-accent);
  box-shadow: 0 0 0 2px var(--color-focus-ring);
}

@media (max-width: 860px) {
  .editor-grid {
    grid-template-columns: 1fr;
  }

  .editor-sidebar {
    position: static;
  }

  .editor-header {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
