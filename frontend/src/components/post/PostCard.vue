<template>
  <article
    class="post-card panel"
    :class="{ 'is-pinned': post.is_pinned, 'is-featured': post.is_featured }"
    role="link"
    tabindex="0"
    @click="goToDetail"
    @keydown.enter.prevent="goToDetail"
    @keydown.space.prevent="goToDetail"
  >
    <div class="post-header">
      <RouterLink
        v-if="post.board"
        class="post-board-tag"
        :to="{ name: 'board', params: { slug: post.board.slug } }"
        @click.stop
      >
        {{ post.board.name }}
      </RouterLink>
      <span v-if="post.is_pinned" class="pin-badge">置顶</span>
      <span v-if="post.is_featured" class="feat-badge">精</span>
    </div>

    <h3 class="post-title">
      <RouterLink class="post-title-link" :to="{ name: 'post-detail', params: { id: post.id } }">{{ post.title }}</RouterLink>
    </h3>

    <div class="post-meta">
      <span class="post-author">
        <RouterLink
          v-if="!post.is_anonymous && post.author?.id"
          :to="{ name: 'user-profile', params: { id: post.author.id } }"
          @click.stop
        >
          {{ post.author?.nickname || post.author?.username || '未知' }}
        </RouterLink>
        <template v-else>{{ post.is_anonymous ? '匿名 ' + (post.temp_author_id || '游客') : (post.author?.nickname || post.author?.username || '未知') }}</template>
      </span>
      <span class="post-time">{{ formatTime(post.created_at) }}</span>
      <span class="post-views">{{ post.view_count ?? 0 }} 浏览</span>
      <span class="post-comments">{{ post.comment_count ?? 0 }} 评论</span>
    </div>
  </article>
</template>

<script setup>
import { RouterLink, useRouter } from 'vue-router'

const props = defineProps({
  post: {
    type: Object,
    required: true,
  },
})

const router = useRouter()

function goToDetail() {
  if (!props.post?.id) return
  router.push({ name: 'post-detail', params: { id: props.post.id } })
}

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
</script>

<style scoped>
.post-card {
  padding: 18px 20px;
  display: grid;
  gap: 10px;
  cursor: pointer;
}

.post-card:focus-visible {
  outline: 3px solid rgba(37, 99, 235, 0.25);
  outline-offset: 2px;
}

.post-card.is-pinned {
  border-left: 3px solid var(--accent);
}

.post-card.is-featured {
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.03), transparent);
}

.post-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.post-board-tag {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--accent);
  padding: 3px 8px;
  border-radius: 6px;
  background: rgba(37, 99, 235, 0.08);
  text-decoration: none;
}

.post-board-tag:hover {
  background: rgba(37, 99, 235, 0.15);
}

.pin-badge, .feat-badge {
  font-size: 0.72rem;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 5px;
}

.pin-badge {
  color: var(--accent);
  background: rgba(37, 99, 235, 0.1);
}

.feat-badge {
  color: var(--accent-warm);
  background: rgba(245, 158, 11, 0.1);
}

.post-title {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 700;
  line-height: 1.4;
  color: var(--text-primary);
}

.post-title-link {
  text-decoration: none;
  color: var(--text-primary);
}

.post-title-link:hover {
  color: var(--accent);
}

.post-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 0.82rem;
  color: var(--text-secondary);
}

.post-meta span::before {
  content: '·';
  margin-right: 6px;
}

.post-meta span:first-child::before {
  content: '';
}

.post-author a {
  text-decoration: none;
  color: var(--text-secondary);
}

.post-author a:hover {
  color: var(--accent);
}
</style>
