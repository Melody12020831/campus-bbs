<template>
  <section class="board-view">
    <div v-if="loading" class="loading-text">加载中...</div>
    <div v-else-if="!postStore.currentBoard" class="error-text">板块不存在</div>
    <template v-else>
      <div class="board-header panel">
        <div class="board-icon">{{ postStore.currentBoard.name?.charAt(0) || 'B' }}</div>
        <div class="board-detail">
          <h1 class="board-title">{{ postStore.currentBoard.name }}</h1>
          <p class="board-desc">{{ postStore.currentBoard.description || '暂无描述' }}</p>
          <div class="board-meta">
            <span>{{ postStore.boardPostCount }} 帖子</span>
            <span v-if="postStore.currentBoard.moderator">
              版主: {{ postStore.currentBoard.moderator.nickname || postStore.currentBoard.moderator.username }}
            </span>
          </div>
        </div>
      </div>

      <div class="board-toolbar">
        <div class="sort-tabs">
          <button :class="{ active: ordering === '-created_at' }" @click="setOrdering('-created_at')">最新</button>
          <button :class="{ active: ordering === '-hot_score' }" @click="setOrdering('-hot_score')">最热</button>
        </div>
        <RouterLink class="primary-button" :to="{ name: 'post-create' }">发布新帖</RouterLink>
      </div>

      <div v-if="postsLoading" class="loading-text">加载帖子中...</div>
      <div v-else-if="!postStore.boardPosts.length" class="empty-text">该板块暂无帖子</div>
      <div v-else class="posts-list">
        <PostCard v-for="post in postStore.boardPosts" :key="post.id" :post="post" />
      </div>

      <div v-if="postStore.boardHasNext || postStore.boardHasPrev" class="pagination">
        <button
          class="secondary-button"
          :disabled="!postStore.boardHasPrev"
          @click="loadPrev"
        >上一页</button>
        <span class="page-info">第 {{ postStore.boardCurrentPage }} 页</span>
        <button
          class="secondary-button"
          :disabled="!postStore.boardHasNext"
          @click="loadNext"
        >下一页</button>
      </div>
    </template>
  </section>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { usePostStore } from '../../stores/post'
import PostCard from '../../components/post/PostCard.vue'

const route = useRoute()
const postStore = usePostStore()
const ordering = ref('-created_at')
const loading = ref(true)
const postsLoading = ref(false)

async function loadBoard() {
  const slug = route.params.slug
  if (!slug) return
  loading.value = true
  postsLoading.value = true
  postStore.boardPosts = []
  await postStore.fetchBoardDetail(slug)
  await postStore.fetchBoardPosts({ slug, ordering: ordering.value })
  loading.value = false
  postsLoading.value = false
}

let unwatch = null
onMounted(() => {
  loadBoard()
  unwatch = watch(() => route.params.slug, (newSlug) => {
    if (!newSlug) return
    ordering.value = '-created_at'
    loadBoard()
  })
})

function setOrdering(val) {
  ordering.value = val
  postsLoading.value = true
  postStore.fetchBoardPosts({ slug: route.params.slug, ordering: val })
    .finally(() => { postsLoading.value = false })
}

function loadNext() {
  postsLoading.value = true
  postStore.loadNextBoardPosts().finally(() => { postsLoading.value = false })
}

function loadPrev() {
  postsLoading.value = true
  const page = Math.max(1, postStore.boardCurrentPage - 1)
  postStore.fetchBoardPosts({ slug: route.params.slug, ordering: ordering.value, page }).finally(() => { postsLoading.value = false })
}
</script>

<style scoped>
.board-view {
  display: grid;
  gap: 16px;
}

.board-header {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 18px;
  padding: 22px 24px;
}

.board-icon {
  width: 56px;
  height: 56px;
  display: grid;
  place-items: center;
  border-radius: 14px;
  font-weight: 800;
  font-size: 1.2rem;
  color: #ffffff;
  background: linear-gradient(135deg, var(--accent), var(--accent-strong));
}

.board-detail {
  display: grid;
  gap: 6px;
}

.board-title {
  margin: 0;
  font-size: 1.3rem;
}

.board-desc {
  margin: 0;
  color: var(--text-secondary);
}

.board-meta {
  display: flex;
  gap: 12px;
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.board-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sort-tabs {
  display: flex;
  gap: 4px;
}

.sort-tabs button {
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 6px 14px;
  font-size: 0.88rem;
  font-weight: 600;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.18s ease;
}

.sort-tabs button.active {
  background: var(--accent);
  border-color: var(--accent);
  color: white;
}

.sort-tabs button:hover:not(.active) {
  border-color: var(--accent);
  color: var(--accent);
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

.page-info {
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.loading-text, .empty-text, .error-text {
  padding: 24px 0;
  text-align: center;
  color: var(--text-secondary);
}
</style>
