<template>
  <section class="post-detail-view">
    <RouterLink class="back-link" to="/">返回首页</RouterLink>

    <div v-if="loading" class="state-block">正在加载帖子...</div>

    <div v-else-if="error" class="state-block state-block--error">
      <p>{{ error }}</p>
      <button type="button" class="retry-button" @click="loadPostPage">重试</button>
    </div>

    <article v-else-if="post" class="post-article">
      <div class="post-tags">
        <span v-if="post.board" class="tag">{{ post.board.name }}</span>
        <span v-if="post.is_pinned" class="tag tag--pin">置顶</span>
        <span v-if="post.is_featured" class="tag tag--feature">精华</span>
      </div>

      <h1 class="post-title">{{ post.title }}</h1>

      <hr class="divider" />

      <div class="post-meta-row">
        <div class="meta-left">
          <span class="meta-label">{{ formattedCreatedAt }}</span>
          <span class="meta-sep">&middot;</span>
          <span class="meta-label">{{ post.view_count ?? 0 }} 浏览</span>
          <span v-if="post.comment_count !== undefined" class="meta-sep">&middot;</span>
          <span v-if="post.comment_count !== undefined" class="meta-label">
            {{ post.comment_count }} 评论
          </span>
        </div>

        <component
          :is="canClickAuthor ? 'RouterLink' : 'div'"
          class="post-author"
          v-bind="canClickAuthor ? { to: authorRoute } : {}"
        >
          <div class="avatar" :class="{ 'avatar--anon': post.is_anonymous }">
            {{ authorInitial }}
          </div>
          <span class="author-name">{{ authorName }}</span>
        </component>
      </div>

      <div class="post-body" v-html="renderedBody"></div>

      <section v-if="attachments.length" class="attachment-section">
        <h2 class="attachment-title">附件</h2>
        <div class="attachment-grid">
          <a
            v-for="attachment in attachments"
            :key="attachment.url || attachment.name"
            class="attachment-item"
            :href="attachment.url"
            target="_blank"
            rel="noreferrer"
          >
            <img
              v-if="attachment.type === 'image'"
              class="attachment-image"
              :src="attachment.url"
              :alt="attachment.name || 'post attachment'"
            />
            <span v-else class="attachment-file">{{ attachment.name || attachment.url }}</span>
          </a>
        </div>
      </section>

      <ActionBar
        :liked="postInteraction.liked"
        :like-count="postInteraction.likeCount"
        :favorited="postInteraction.favorited"
        :busy-target="interactionBusyTarget"
        :like-animating="interactionStore.isAnimating(`like:post:${post.id}`)"
        :favorite-animating="interactionStore.isAnimating(`favorite:${post.id}`)"
        @like="togglePostLike"
        @favorite="toggleFavorite"
        @report="openReportDialog('post', post.id)"
      />

      <CommentList
        :comments="comments"
        :total-count="commentTotal"
        :loading="commentsLoading"
        :error="commentsError"
        :has-more="Boolean(nextCommentsUrl)"
        :sort-order="commentSort"
        :is-comment-animating="isCommentAnimating"
        @load-more="fetchComments({ append: true })"
        @retry="fetchComments()"
        @sort-change="changeCommentSort"
        @reply="setReplyTarget"
        @like-comment="toggleCommentLike"
        @report-comment="openReportDialog('comment', $event.id)"
      />

      <CommentInput
        :submitting="commentSubmitting"
        :error="commentSubmitError"
        :reply-target="replyTarget"
        :allow-anonymous="post.is_anonymous"
        :reset-key="commentInputResetKey"
        @submit="submitComment"
        @cancel-reply="replyTarget = null"
      />

      <ReportDialog
        :open="reportDialogOpen"
        :submitting="reportSubmitting"
        :error="reportError"
        @close="closeReportDialog"
        @submit="submitReport"
      />
    </article>
  </section>
</template>

/**
 * 帖子详情页：展示正文、评论列表及交互操作
 */
<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import MarkdownIt from 'markdown-it'
import sub from 'markdown-it-sub'
import sup from 'markdown-it-sup'
import client, { getStoredAccessToken } from '../../api/client'
import CommentList from '../../components/comment/CommentList.vue'
import CommentInput from '../../components/comment/CommentInput.vue'
import ActionBar from '../../components/post/ActionBar.vue'
import ReportDialog from '../../components/report/ReportDialog.vue'
import { useInteractionStore } from '../../stores/interaction'
import { useUserStore } from '../../stores/user'

const route = useRoute()
const interactionStore = useInteractionStore()
const userStore = useUserStore()
const markdown = new MarkdownIt({
  html: true,
  breaks: true,
  linkify: true,
}).use(sub).use(sup)

const post = ref(null)
const loading = ref(false)
const error = ref('')
const comments = ref([])
const commentTotal = ref(0)
const nextCommentsUrl = ref('')
const commentsLoading = ref(false)
const commentsError = ref('')
const commentSort = ref('oldest')
const replyTarget = ref(null)
const commentSubmitting = ref(false)
const commentSubmitError = ref('')
const commentInputResetKey = ref(0)
const interactionBusyTarget = ref('')
const postInteraction = ref({
  liked: false,
  likeCount: 0,
  favorited: false,
})
const reportDialogOpen = ref(false)
const reportSubmitting = ref(false)
const reportError = ref('')
const reportTarget = ref(null)

const postId = computed(() => route.params.id)

const authorName = computed(() => {
  if (!post.value) return ''
  if (post.value.is_anonymous) return `匿名用户 #${post.value.id}`
  return post.value.author?.nickname || post.value.author?.username || '未知用户'
})

const canClickAuthor = computed(() => {
  return post.value && !post.value.is_anonymous && post.value.author?.id
})

const isSelfAuthor = computed(() => {
  return canClickAuthor.value && post.value.author.id === userStore.user?.id
})

const authorRoute = computed(() => {
  if (isSelfAuthor.value) return { name: 'profile' }
  return { name: 'user-profile', params: { id: post.value?.author?.id } }
})

const authorInitial = computed(() => {
  if (!post.value) return ''
  if (post.value.is_anonymous) return '?'
  return authorName.value.trim().charAt(0).toUpperCase() || 'U'
})

const formattedCreatedAt = computed(() => {
  if (!post.value?.created_at) return '未知时间'
  const date = new Date(post.value.created_at)
  if (Number.isNaN(date.getTime())) return post.value.created_at
  return new Intl.DateTimeFormat('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
})

const renderedBody = computed(() => markdown.render(post.value?.body || ''))

const attachments = computed(() => {
  const rawAttachments = post.value?.attachments || post.value?.images || []
  if (!Array.isArray(rawAttachments)) return []

  return rawAttachments
    .map((item) => {
      if (typeof item === 'string') {
        return {
          url: item,
          name: item.split('/').pop(),
          type: isImageUrl(item) ? 'image' : 'file',
        }
      }

      const url = item.url || item.file || item.image
      if (!url) return null

      return {
        url,
        name: item.name || item.filename || url.split('/').pop(),
        type: item.type || (isImageUrl(url) ? 'image' : 'file'),
      }
    })
    .filter(Boolean)
})

function isImageUrl(url) {
  return /\.(png|jpe?g|gif|webp|avif|svg)$/i.test(url)
}

/** 加载帖子正文数据，成功后同步收藏状态 */
async function fetchPost() {
  if (!postId.value) return false

  loading.value = true
  error.value = ''
  post.value = null
  comments.value = []
  commentTotal.value = 0
  nextCommentsUrl.value = ''
  commentsError.value = ''

  try {
    post.value = await client.get(`/posts/${postId.value}/`)
    if (!post.value || typeof post.value !== 'object') {
      throw new Error('帖子接口返回了无效数据。')
    }
    postInteraction.value.liked = Boolean(post.value.liked ?? postInteraction.value.liked)
    postInteraction.value.likeCount = post.value.like_count ?? postInteraction.value.likeCount
    await syncFavoriteStatus()
    return true
  } catch (err) {
    error.value = getPostLoadError(err)
    return false
  } finally {
    loading.value = false
  }
}

function normalizeCommentForUi(comment) {
  return {
    ...comment,
    liked: comment.liked ?? false,
    like_count: comment.like_count ?? 0,
    replies: (comment.replies || []).map(normalizeCommentForUi),
  }
}

/** 加载评论列表，支持追加分页；自动构建树结构并排序 */
async function fetchComments({ append = false } = {}) {
  if (!postId.value || !post.value) return

  commentsLoading.value = true
  commentsError.value = ''

  try {
    const url = append && nextCommentsUrl.value
      ? toClientUrl(nextCommentsUrl.value)
      : `/posts/${postId.value}/comments/`
    const params = append
      ? undefined
      : { ordering: commentSort.value === 'newest' ? '-created_at' : 'created_at' }
    const payload = await client.get(url, { params })
    const results = Array.isArray(payload?.results) ? payload.results : payload
    if (!Array.isArray(results)) {
      throw new Error('评论接口返回了无效数据。')
    }

    const mergedComments = append ? [...comments.value, ...results] : results
    comments.value = sortCommentTree(buildCommentTree(mergedComments)).map(normalizeCommentForUi)
    commentTotal.value = payload?.count ?? comments.value.length
    nextCommentsUrl.value = payload?.next || ''
  } catch (err) {
    commentsError.value = err.response?.data?.message || err.message || '加载评论失败。'
  } finally {
    commentsLoading.value = false
  }
}

/** 将扁平评论列表转换为树形结构（通过 parent 字段关联） */
function buildCommentTree(items) {
  if (!Array.isArray(items)) return []

  const byId = new Map()
  const roots = []

  flattenComments(items).forEach((item) => {
    byId.set(item.id, { ...item, replies: [] })
  })

  byId.forEach((item) => {
    const parentId = typeof item.parent === 'object' ? item.parent?.id : item.parent
    if (parentId && byId.has(parentId)) {
      byId.get(parentId).replies.push(item)
    } else if (!parentId) {
      roots.push(item)
    }
  })

  return roots
}

/** 递归展开多层嵌套的评论列表（含 replies 字段） */
function flattenComments(items) {
  const flattened = []
  const seen = new Set()

  const visit = (comment) => {
    if (!comment || seen.has(comment.id)) return

    seen.add(comment.id)
    flattened.push(comment)
    const replies = comment.replies || []
    replies.forEach(visit)
  }

  items.forEach(visit)
  return flattened
}

/** 按时间排序评论树，根评论根据 sortOrder 排序，回复始终正序 */
function sortCommentTree(items) {
  const direction = commentSort.value === 'newest' ? -1 : 1

  return [...items]
    .sort((left, right) => direction * compareDate(left.created_at, right.created_at))
    .map((item) => ({
      ...item,
      replies: sortReplies(item.replies || []),
    }))
}

function sortReplies(items) {
  return [...items]
    .sort((left, right) => compareDate(left.created_at, right.created_at))
    .map((item) => ({
      ...item,
      replies: sortReplies(item.replies || []),
    }))
}

function compareDate(left, right) {
  return new Date(left || 0).getTime() - new Date(right || 0).getTime()
}

/** 将后端返回的完整 URL 转换为客户端相对路径 */
function toClientUrl(url) {
  if (!url) return url
  try {
    const parsed = new URL(url)
    return `${parsed.pathname.replace(/^\/api/, '')}${parsed.search}`
  } catch {
    return url.replace(/^\/api/, '')
  }
}

/** 切换评论排序并重新加载 */
function changeCommentSort(sortOrder) {
  if (commentSort.value === sortOrder) return
  commentSort.value = sortOrder
  fetchComments()
}

function setReplyTarget(comment) {
  replyTarget.value = comment
  commentSubmitError.value = ''
}

/** 切换帖子点赞状态 */
async function togglePostLike() {
  if (!ensureLoggedIn('请先登录再点赞帖子。')) return

  interactionBusyTarget.value = 'like'
  try {
    const data = await interactionStore.toggleLikeStatus('post', post.value.id)
    postInteraction.value.liked = Boolean(data.liked)
    postInteraction.value.likeCount = data.likeCount ?? postInteraction.value.likeCount
  } catch (err) {
    commentSubmitError.value = getRequestError(err, '更新点赞失败。')
  } finally {
    interactionBusyTarget.value = ''
  }
}

/** 切换评论点赞状态 */
async function toggleCommentLike(comment) {
  if (!ensureLoggedIn('请先登录再点赞评论。')) return

  try {
    const data = await interactionStore.toggleLikeStatus('comment', comment.id)
    updateCommentInTree(comment.id, {
      liked: Boolean(data.liked),
      like_count: data.likeCount ?? comment.like_count,
    })
  } catch (err) {
    commentSubmitError.value = getRequestError(err, '更新评论点赞失败。')
  }
}

/** 切换帖子收藏状态 */
async function toggleFavorite() {
  if (!ensureLoggedIn('请先登录再收藏帖子。')) return

  interactionBusyTarget.value = 'favorite'
  try {
    const data = postInteraction.value.favorited
      ? await interactionStore.removeFavoriteStatus(post.value.id)
      : await interactionStore.addFavoriteStatus(post.value.id)
    postInteraction.value.favorited = Boolean(data?.favorited)
  } catch (err) {
    if (err.message === '已经收藏过了' || err.response?.data?.code === 1001) {
      postInteraction.value.favorited = true
      commentSubmitError.value = err.message
      return
    }
    commentSubmitError.value = getRequestError(err, '收藏帖子失败。')
  } finally {
    interactionBusyTarget.value = ''
  }
}

/** 从 store 同步当前帖子的收藏状态 */
async function syncFavoriteStatus() {
  if (!hasAccessToken() || !post.value?.id) return

  try {
    await interactionStore.loadFavoriteStatus()
    postInteraction.value.favorited = Boolean(interactionStore.favoriteMap[post.value.id]?.favorited)
  } catch {
    postInteraction.value.favorited = false
  }
}

function isCommentAnimating(commentId) {
  return interactionStore.isAnimating(`like:comment:${commentId}`)
}

/** 打开举报弹窗 */
function openReportDialog(type, id) {
  if (!ensureLoggedIn('请先登录再举报内容。')) return

  reportTarget.value = { type, id }
  reportError.value = ''
  reportDialogOpen.value = true
}

function closeReportDialog() {
  reportDialogOpen.value = false
  reportTarget.value = null
  reportError.value = ''
}

/** 提交举报内容 */
async function submitReport(reason) {
  if (!reportTarget.value) return

  reportSubmitting.value = true
  reportError.value = ''

  try {
    const payload = { reason }
    if (reportTarget.value.type === 'post') {
      payload.post = reportTarget.value.id
    } else {
      payload.comment = reportTarget.value.id
    }
    await client.post('/interactions/report/', payload)
    closeReportDialog()
  } catch (err) {
    reportError.value = getRequestError(err, '举报提交失败。')
  } finally {
    reportSubmitting.value = false
  }
}

/** 在评论树中更新指定评论的部分字段 */
function updateCommentInTree(commentId, patch) {
  const applyPatch = (items) => items.map((item) => {
    if (item.id === commentId) {
      return { ...item, ...patch }
    }
    return { ...item, replies: applyPatch(item.replies || []) }
  })

  comments.value = applyPatch(comments.value)
}

/** 提交新评论或回复，自动追加到列表树中 */
async function submitComment(payload) {
  if (!ensureLoggedIn('请先登录再评论。')) return

  commentSubmitting.value = true
  commentSubmitError.value = ''

  try {
    const requestBody = {
      body: payload.body,
      is_anonymous: payload.is_anonymous,
    }

    const isReply = !!replyTarget.value
    if (isReply) {
      requestBody.parent = replyTarget.value.id
      requestBody.quote_id = replyTarget.value.id
    }

    const newComment = await client.post(`/posts/${postId.value}/comments/`, requestBody)
    replyTarget.value = null
    commentInputResetKey.value += 1

    // 直接将新评论追加到列表，避免重新获取导致的重复
    const normalized = normalizeCommentForUi(newComment)
    if (isReply) {
      // 回复评论时，添加到父评论的 replies 中
      comments.value = addReplyToTree(comments.value, normalized)
    } else {
      // 直接评论，添加到根列表
      comments.value = [normalized, ...comments.value]
    }
    commentTotal.value += 1
  } catch (err) {
    commentSubmitError.value = err.response?.data?.message
      || extractFirstError(err.response?.data?.data)
      || err.message
      || '发送评论失败。'
  } finally {
    commentSubmitting.value = false
  }
}

function addReplyToTree(items, newReply) {
  return items.map((item) => {
    if (item.id === newReply.parent || item.id === newReply.parent?.id) {
      return { ...item, replies: [...(item.replies || []), newReply] }
    }
    if (item.replies?.length) {
      return { ...item, replies: addReplyToTree(item.replies, newReply) }
    }
    return item
  })
}

function ensureLoggedIn(message) {
  if (hasAccessToken()) return true
  commentSubmitError.value = message
  return false
}

function hasAccessToken() {
  return Boolean(
    getStoredAccessToken(),
  )
}

function getRequestError(err, fallback) {
  return err.response?.data?.message
    || err.message
    || extractFirstError(err.response?.data?.data)
    || fallback
}

function getPostLoadError(err) {
  if (err?.status === 404 || err?.response?.status === 404) {
    return '帖子不存在或已被删除。'
  }
  return getRequestError(err, '加载帖子失败。')
}

function extractFirstError(data) {
  if (!data || typeof data !== 'object') return ''
  const firstValue = Object.values(data)[0]
  return Array.isArray(firstValue) ? firstValue[0] : String(firstValue || '')
}

let isMounted = false

/** 页面挂载和路由切换时加载帖子及评论 */
async function loadPostPage() {
  if (!postId.value) return
  if (!isMounted) {
    isMounted = true
  }
  if (await fetchPost()) {
    await fetchComments()
  }
}

onMounted(loadPostPage)
watch(postId, (newId, oldId) => {
  if (newId !== oldId && newId) {
    loadPostPage()
  }
})
</script>

<style scoped>
.post-detail-view {
  color: var(--color-text-primary);
  font-family: var(--font-sans);
  padding: var(--space-10) 0 var(--space-16);
}

.back-link {
  display: inline-flex;
  font-family: var(--font-mono);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  letter-spacing: 1.6px;
  margin-bottom: var(--space-10);
  text-decoration: none;
  text-transform: uppercase;
}

.back-link:hover {
  color: var(--color-text-primary);
}

.state-block {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  padding: var(--space-6);
}

.state-block--error {
  background: var(--color-danger-light);
  border-color: color-mix(in srgb, var(--color-danger), transparent 70%);
  color: var(--color-danger);
}

.state-block p {
  margin: 0 0 var(--space-4);
}

.retry-button {
  background: transparent;
  border: 1px solid var(--color-danger);
  border-radius: var(--radius-full);
  color: var(--color-danger);
  cursor: pointer;
  font-family: var(--font-mono);
  letter-spacing: 1.4px;
  padding: 6px var(--space-3);
}

.post-tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
}

.tag {
  background: transparent;
  border: 1px solid currentColor;
  border-radius: var(--radius-full);
  color: var(--color-accent);
  font-size: 11px;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1.5px;
  padding: 3px var(--space-2);
  text-transform: uppercase;
}

.tag--pin {
  background: var(--color-danger-light);
  color: var(--color-danger);
}

.tag--feature {
  background: var(--color-warm-light);
  color: var(--color-warm);
}

.post-title {
  font-size: var(--text-3xl);
  font-weight: 400;
  letter-spacing: 2px;
  line-height: var(--leading-tight);
  margin: 0 0 var(--space-6);
  max-width: 820px;
  text-transform: uppercase;
}

.divider {
  border: none;
  border-top: 1px solid var(--color-divider);
  margin: var(--space-8) 0;
}

.post-meta-row {
  align-items: center;
  display: flex;
  gap: var(--space-4);
  justify-content: space-between;
  margin-bottom: var(--space-10);
}

.meta-left {
  align-items: center;
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.meta-label,
.meta-sep {
  color: var(--color-text-muted);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  letter-spacing: 1px;
}

.post-author {
  align-items: center;
  display: flex;
  flex-shrink: 0;
  gap: var(--space-2);
  text-decoration: none;
  color: inherit;
}

a.post-author:hover .author-name {
  color: var(--color-accent);
}

a.post-author {
  cursor: pointer;
}

.avatar {
  align-items: center;
  background: var(--color-accent);
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  color: #FFFFFF;
  display: flex;
  flex-shrink: 0;
  font-size: 12px;
  font-family: var(--font-mono);
  font-weight: 400;
  height: 28px;
  justify-content: center;
  width: 28px;
}

.avatar--anon {
  background: var(--color-border);
  color: var(--color-text-muted);
}

.author-name {
  font-size: var(--text-sm);
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
}

.post-body {
  color: var(--color-text-primary);
  font-family: var(--font-reading);
  font-size: var(--text-lg);
  line-height: var(--leading-relaxed);
}

.post-body :deep(h1),
.post-body :deep(h2),
.post-body :deep(h3) {
  font-family: var(--font-sans);
  line-height: var(--leading-tight);
}

.post-body :deep(h1) {
  font-size: var(--text-2xl);
  margin: var(--space-10) 0 var(--space-4);
}

.post-body :deep(h2) {
  font-size: var(--text-xl);
  margin: var(--space-8) 0 var(--space-3);
}

.post-body :deep(h3) {
  font-size: var(--text-base);
  margin: var(--space-6) 0 var(--space-2);
}

.post-body :deep(p) {
  margin: 0 0 var(--space-4);
}

.post-body :deep(a) {
  color: var(--color-link);
}

.post-body :deep(ul),
.post-body :deep(ol) {
  margin: 0 0 var(--space-4);
  padding-left: var(--space-6);
}

.post-body :deep(blockquote) {
  border-left: 2px solid var(--color-divider);
  color: var(--color-text-secondary);
  font-size: var(--text-base);
  font-style: italic;
  margin: var(--space-4) 0;
  padding: var(--space-4) var(--space-5);
}

.post-body :deep(code) {
  background: var(--color-border-light);
  border-radius: var(--radius-xs);
  font-family: var(--font-mono);
  font-size: 0.85em;
  padding: 2px 5px;
}

.post-body :deep(pre) {
  background: var(--color-code-bg);
  border-radius: var(--radius-md);
  color: var(--color-code-text);
  font-size: var(--text-sm);
  line-height: 1.6;
  margin: var(--space-4) 0;
  overflow-x: auto;
  padding: var(--space-5);
}

.post-body :deep(pre code) {
  background: none;
  color: inherit;
  padding: 0;
}

.post-body :deep(img) {
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
  display: block;
  height: auto;
  margin: var(--space-6) 0;
  max-width: 100%;
}

.attachment-section {
  border-top: 1px solid var(--color-border-light);
  margin-top: var(--space-10);
  padding-top: var(--space-6);
}

.attachment-title {
  font-size: var(--text-base);
  margin: 0 0 var(--space-4);
}

.attachment-grid {
  display: grid;
  gap: var(--space-3);
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
}

.attachment-item {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  overflow: hidden;
  text-decoration: none;
}

.attachment-image {
  display: block;
  height: auto;
  width: 100%;
}

.attachment-file {
  display: block;
  padding: var(--space-4);
}

@media (max-width: 640px) {
  .post-detail-view {
    padding-top: var(--space-6);
  }

  .post-title {
    font-size: var(--text-2xl);
  }

  .post-meta-row {
    align-items: flex-start;
    flex-direction: column-reverse;
  }
}
</style>
