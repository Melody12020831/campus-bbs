<template>
  <section class="new-topics-view">
    <div class="new-topics-header panel">
      <div>
        <p class="panel-kicker">Latest Topics</p>
        <h1>新帖</h1>
        <p>按发布时间查看全站最新帖子</p>
      </div>
      <RouterLink class="primary-button" :to="{ name: 'post-create' }">发布新帖</RouterLink>
    </div>

    <div class="new-topics-toolbar">
      <div class="sort-tabs" aria-label="帖子排序">
        <button :class="{ active: ordering === '-created_at' }" @click="setOrdering('-created_at')">最新</button>
        <button :class="{ active: ordering === 'hot_score' }" @click="setOrdering('hot_score')">最热</button>
        <button :class="{ active: ordering === 'comments' }" @click="setOrdering('comments')">回复最多</button>
      </div>
      <span class="topic-count">共 {{ postStore.postCount }} 篇帖子</span>
    </div>

    <div v-if="loading" class="loading-text">加载帖子中...</div>
    <div v-else-if="!postStore.posts.length" class="empty-text">暂无新帖</div>
    <div v-else class="posts-list">
      <PostCard v-for="post in postStore.posts" :key="post.id" :post="post" />
    </div>

    <div v-if="postStore.hasNextPage || postStore.hasPreviousPage" class="pagination">
      <button
        class="secondary-button"
        :disabled="!postStore.hasPreviousPage || loading"
        @click="loadPrev"
      >上一页</button>
      <span class="page-info">第 {{ postStore.currentPage }} 页</span>
      <button
        class="secondary-button"
        :disabled="!postStore.hasNextPage || loading"
        @click="loadNext"
      >下一页</button>
    </div>
  </section>
</template>

/**
 * 最新帖子页面：按时间倒序展示全站新帖
 */
<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'

import PostCard from '../../components/post/PostCard.vue'
import { usePostStore } from '../../stores/post'

const postStore = usePostStore()
const ordering = ref('-created_at')
const loading = ref(false)

/** 加载最新帖子列表，支持分页 */
async function loadPosts(page = 1) {
  loading.value = true
  await postStore.fetchPosts({ page, ordering: ordering.value })
  loading.value = false
}

/** 切换排序方式并重置到第一页 */
function setOrdering(value) {
  if (ordering.value === value) return
  ordering.value = value
  loadPosts(1)
}

/** 加载下一页 */
function loadNext() {
  if (!postStore.hasNextPage) return
  loadPosts(postStore.currentPage + 1)
}

/** 加载上一页 */
function loadPrev() {
  if (!postStore.hasPreviousPage) return
  loadPosts(Math.max(1, postStore.currentPage - 1))
}

onMounted(() => {
  loadPosts()
})
</script>

<style scoped>
.new-topics-view {
  display: grid;
  gap: 16px;
}

.new-topics-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
  padding: 24px;
}

.new-topics-header h1 {
  margin: 0 0 6px;
  font-size: 1.45rem;
}

.new-topics-header p {
  margin: 0;
  color: var(--text-secondary);
}

.new-topics-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.sort-tabs {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.sort-tabs button {
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 6px 14px;
  font-size: 0.88rem;
  font-weight: 400;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.18s ease;
}

.sort-tabs button.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #FFFFFF;
}

.sort-tabs button:hover:not(.active) {
  border-color: var(--accent);
  color: var(--accent);
}

.topic-count,
.page-info {
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.posts-list {
  display: grid;
  gap: 12px;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  padding: 16px 0;
}

.loading-text,
.empty-text {
  padding: 24px 0;
  text-align: center;
  color: var(--text-secondary);
}

@media (max-width: 640px) {
  .new-topics-header,
  .new-topics-toolbar {
    align-items: stretch;
    flex-direction: column;
  }

  .new-topics-header .primary-button {
    width: 100%;
  }
}
</style>
