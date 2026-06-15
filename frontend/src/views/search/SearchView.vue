<template>
  <section class="search-view">
    <div class="search-header panel">
      <h1>搜索结果</h1>
      <p v-if="query" class="search-query-label">关键词: <strong>{{ query }}</strong></p>
    </div>

    <div v-if="loading" class="loading-text">搜索中...</div>
    <div v-else-if="!query" class="empty-text">请输入搜索关键词</div>
    <div v-else-if="!postStore.searchResults.length" class="empty-text">未找到相关帖子</div>
    <template v-else>
      <p class="results-count">共找到 {{ postStore.searchCount }} 条结果</p>
      <div class="results-list">
        <PostCard v-for="post in postStore.searchResults" :key="post.id" :post="post" />
      </div>

      <div v-if="postStore.searchHasNext || postStore.searchHasPrev" class="pagination">
        <button
          class="secondary-button"
          :disabled="!postStore.searchHasPrev"
          @click="loadPrev"
        >上一页</button>
        <span class="page-info">第 {{ postStore.searchPage }} 页</span>
        <button
          class="secondary-button"
          :disabled="!postStore.searchHasNext"
          @click="loadNext"
        >下一页</button>
      </div>
    </template>
  </section>
</template>

/**
 * 搜索页面：全文搜索帖子并展示结果
 */
<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { usePostStore } from '../../stores/post'
import PostCard from '../../components/post/PostCard.vue'

const route = useRoute()
const postStore = usePostStore()
const query = ref('')
const loading = ref(false)

/** 执行搜索，清空旧结果后发起新查询 */
async function doSearch(q) {
  if (!q) {
    query.value = ''
    postStore.searchResults = []
    return
  }
  query.value = q
  loading.value = true
  postStore.searchResults = []
  await postStore.search({ query: q, page: 1 })
  loading.value = false
}

onMounted(() => doSearch(route.query.q))

watch(() => route.query.q, (newQ) => doSearch(newQ))

function loadNext() {
  postStore.loadNextSearch()
}

function loadPrev() {
  const page = Math.max(1, postStore.searchPage - 1)
  postStore.search({ query: query.value, page })
}
</script>

<style scoped>
.search-view {
  display: grid;
  gap: 16px;
}

.search-header {
  padding: 22px 24px;
}

.search-header h1 {
  margin: 0 0 8px;
  font-size: 1.5rem;
}

.search-query-label {
  margin: 0;
  color: var(--text-secondary);
}

.results-count {
  margin: 0;
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.results-list {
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

.loading-text, .empty-text {
  padding: 32px 0;
  text-align: center;
  color: var(--text-secondary);
}
</style>