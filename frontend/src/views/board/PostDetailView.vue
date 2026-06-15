<template>
  <section class="post-detail-view">
    <div v-if="loading" class="loading-text">加载中...</div>
    <div v-else-if="!post" class="error-text">帖子不存在或已被删除</div>
    <template v-else>
      <article class="post-detail panel">
        <div class="post-header">
          <RouterLink v-if="post.board" class="post-board-tag" :to="{ name: 'board', params: { slug: post.board.slug } }">
            {{ post.board.name }}
          </RouterLink>
          <span v-if="post.is_pinned" class="pin-badge">置顶</span>
          <span v-if="post.is_featured" class="feat-badge">精</span>
        </div>

        <h1 class="post-title">{{ post.title }}</h1>

        <div class="post-meta">
          <RouterLink v-if="!post.is_anonymous && post.author?.id" class="post-author" :to="{ name: 'user-profile', params: { id: post.author.id } }">
            {{ post.author?.nickname || post.author?.username || '未知' }}
          </RouterLink>
          <span v-else class="post-author">{{ post.is_anonymous ? '匿名' : (post.author?.nickname || post.author?.username || '未知') }}</span>
          <span class="post-time">{{ formatTime(post.created_at) }}</span>
          <span class="post-views">{{ post.view_count ?? 0 }} 浏览</span>
        </div>

        <div class="post-content" v-html="post.body"></div>
      </article>

      <section class="comments-section panel">
        <h2 class="comments-title">{{ post.comment_count ?? 0 }} 评论</h2>

        <div v-if="commentsLoading" class="loading-text">加载评论中...</div>
        <div v-else-if="!comments.length" class="empty-text">暂无评论，来抢沙发吧</div>
        <div v-else class="comments-list">
          <div v-for="comment in comments" :key="comment.id" class="comment-item">
            <div class="comment-meta">
              <RouterLink
                v-if="!comment.is_anonymous && comment.author?.id"
                class="comment-author"
                :to="{ name: 'user-profile', params: { id: comment.author.id } }"
              >
                {{ comment.author?.nickname || comment.author?.username || '未知' }}
              </RouterLink>
              <span v-else class="comment-author">{{ comment.is_anonymous ? '匿名' : (comment.author?.nickname || comment.author?.username || '未知') }}</span>
              <span class="comment-time">{{ formatTime(comment.created_at) }}</span>
            </div>
            <div class="comment-content">{{ comment.content }}</div>
          </div>
        </div>
      </section>
    </template>
  </section>
</template>

/**
 * 版块内帖子详情页（独立路由）
 */
<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { usePostStore } from '../../stores/post'
import client from '../../api/client'

const route = useRoute()
const postStore = usePostStore()
const post = ref(null)
const comments = ref([])
const loading = ref(true)
const commentsLoading = ref(true)

/** 加载帖子正文，成功后加载评论 */
async function loadPost() {
  loading.value = true
  const id = route.params.id
  const data = await postStore.fetchPost(id)
  post.value = data
  loading.value = false

  if (data) {
    await loadComments()
  }
}

/** 加载帖子评论列表 */
async function loadComments() {
  commentsLoading.value = true
  try {
    const data = await client.get(`/posts/${route.params.id}/comments/`)
    comments.value = data.results || data || []
  } catch {
    comments.value = []
  }
  commentsLoading.value = false
}

/** 格式化日期为相对时间或绝对时间 */
function formatTime(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const now = new Date()
  const diff = now - d
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + ' 分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + ' 小时前'
  if (diff < 604800000) return Math.floor(diff / 86400000) + ' 天前'
  return d.toLocaleDateString('zh-CN')
}

onMounted(() => {
  loadPost()
})
</script>

<style scoped>
.post-detail-view {
  display: grid;
  gap: 16px;
}

.post-detail {
  padding: 24px 28px;
}

.post-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.post-board-tag {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--accent);
  padding: 3px 8px;
  border-radius: 6px;
  background: var(--color-accent-light);
  text-decoration: none;
}

.post-board-tag:hover {
  background: color-mix(in srgb, var(--color-accent), transparent 85%);
}

.pin-badge, .feat-badge {
  font-size: 0.72rem;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 5px;
}

.pin-badge {
  color: var(--accent);
  background: var(--color-accent-light);
}

.feat-badge {
  color: var(--accent-warm);
  background: rgba(245, 158, 11, 0.1);
}

.post-title {
  margin: 0 0 14px;
  font-size: 1.4rem;
  font-weight: 700;
  line-height: 1.4;
}

.post-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 0.85rem;
  color: var(--text-secondary);
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border);
}

.post-meta a {
  text-decoration: none;
  color: var(--accent);
}

.post-meta a:hover {
  text-decoration: underline;
}

.post-meta span::before {
  content: '·';
  margin-right: 6px;
}

.post-meta span:first-child::before {
  content: '';
}

.post-content {
  line-height: 1.7;
  color: var(--text-primary);
}

.post-content :deep(p) {
  margin: 0 0 12px;
}

.post-content :deep(img) {
  max-width: 100%;
  border-radius: 8px;
}

.comments-section {
  padding: 20px 24px;
}

.comments-title {
  margin: 0 0 16px;
  font-size: 1rem;
}

.comments-list {
  display: grid;
  gap: 16px;
}

.comment-item {
  padding: 14px 16px;
  background: var(--surface-light);
  border-radius: 10px;
}

.comment-meta {
  display: flex;
  gap: 10px;
  font-size: 0.82rem;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.comment-author {
  text-decoration: none;
  color: var(--accent);
  font-weight: 600;
}

.comment-author:hover {
  text-decoration: underline;
}

.comment-content {
  line-height: 1.6;
  color: var(--text-primary);
}

.loading-text, .empty-text, .error-text {
  padding: 24px 0;
  text-align: center;
  color: var(--text-secondary);
}
</style>