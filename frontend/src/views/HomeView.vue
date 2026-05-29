<template>
  <section class="home-view">
    <div class="home-hero panel">
      <p class="panel-kicker">Campus BBS</p>
      <h1>欢迎回到校园论坛</h1>
      <p class="home-subtitle">浏览板块、发现热帖、搜索内容</p>
      <div class="home-actions">
        <RouterLink class="secondary-link" to="/boards">浏览所有板块</RouterLink>
        <RouterLink class="primary-button" :to="{ name: 'post-create' }">发布新帖</RouterLink>
      </div>
    </div>

    <div class="home-layout">
      <div class="home-boards">
        <div class="section-header">
          <h2>板块列表</h2>
          <RouterLink class="text-link" to="/boards">查看全部</RouterLink>
        </div>
        <div v-if="boardsLoading" class="loading-text">加载中...</div>
        <div v-else-if="!postStore.boards.length" class="empty-text">暂无板块</div>
        <div v-else class="home-cards">
          <BoardCard v-for="board in postStore.boards.slice(0, 6)" :key="board.id" :board="board" />
        </div>
      </div>

      <aside class="home-sidebar">
        <div class="hot-posts-panel panel">
          <div class="section-header">
            <h2>热帖推荐</h2>
            <div class="tab-switcher">
              <button :class="{ active: hotTab === 'week' }" @click="switchHotTab('week')">周榜</button>
              <button :class="{ active: hotTab === 'month' }" @click="switchHotTab('month')">月榜</button>
              <button :class="{ active: hotTab === 'all' }" @click="switchHotTab('all')">总榜</button>
            </div>
          </div>
          <div v-if="hotLoading" class="loading-text">加载中...</div>
          <div v-else-if="!postStore.hotPosts.length" class="empty-text">暂无热帖</div>
          <ul v-else class="hot-list">
            <li v-for="(post, idx) in postStore.hotPosts" :key="post.id" class="hot-item">
              <span class="hot-rank" :class="{ top: idx < 3 }">{{ idx + 1 }}</span>
              <RouterLink class="hot-title" :to="{ name: 'post-detail', params: { id: post.id } }">{{ post.title }}</RouterLink>
            </li>
          </ul>
        </div>
      </aside>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { usePostStore } from '../stores/post'
import BoardCard from '../components/board/BoardCard.vue'

const postStore = usePostStore()
const hotTab = ref('week')
const boardsLoading = ref(true)
const hotLoading = ref(true)

onMounted(async () => {
  await Promise.all([
    (async () => {
      await postStore.fetchBoards()
      boardsLoading.value = false
    })(),
    (async () => {
      await postStore.fetchHotPosts(hotTab.value)
      hotLoading.value = false
    })(),
  ])
})

async function switchHotTab(tab) {
  if (hotTab.value === tab) return
  hotTab.value = tab
  hotLoading.value = true
  await postStore.fetchHotPosts(tab)
  hotLoading.value = false
}
</script>

<style scoped>
.home-view {
  display: grid;
  gap: 18px;
}

.home-hero {
  padding: 28px 32px;
}

.home-hero h1 {
  margin: 0 0 8px;
  font-size: clamp(1.6rem, 2vw + 1rem, 2.2rem);
}

.home-subtitle {
  margin: 0 0 20px;
  color: var(--text-secondary);
}

.home-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.home-layout {
  display: grid;
  grid-template-columns: 1fr minmax(280px, 360px);
  gap: 20px;
  align-items: start;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.section-header h2 {
  margin: 0;
  font-size: 1.1rem;
}

.text-link {
  font-size: 0.88rem;
  color: var(--accent);
  font-weight: 600;
}

.text-link:hover {
  text-decoration: underline;
}

.home-cards {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.hot-posts-panel {
  padding: 20px;
  position: sticky;
  top: 90px;
}

.tab-switcher {
  display: flex;
  gap: 4px;
}

.tab-switcher button {
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 4px 10px;
  font-size: 0.82rem;
  font-weight: 600;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.18s ease;
}

.tab-switcher button.active {
  background: var(--accent);
  border-color: var(--accent);
  color: white;
}

.tab-switcher button:hover:not(.active) {
  border-color: var(--accent);
  color: var(--accent);
}

.hot-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 12px;
}

.hot-item {
  display: grid;
  grid-template-columns: 24px 1fr;
  gap: 10px;
  align-items: start;
}

.hot-rank {
  width: 22px;
  height: 22px;
  display: grid;
  place-items: center;
  border-radius: 6px;
  font-size: 0.78rem;
  font-weight: 700;
  background: var(--surface-light);
  color: var(--text-secondary);
}

.hot-rank.top {
  background: linear-gradient(135deg, var(--accent), var(--accent-strong));
  color: white;
}

.hot-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
  text-decoration: none;
}

.hot-title:hover {
  color: var(--accent);
}

.loading-text, .empty-text {
  font-size: 0.9rem;
  color: var(--text-secondary);
  padding: 12px 0;
}

@media (max-width: 1024px) {
  .home-layout {
    grid-template-columns: 1fr;
  }

  .home-sidebar {
    order: -1;
  }

  .hot-posts-panel {
    position: static;
  }
}

@media (max-width: 640px) {
  .home-cards {
    grid-template-columns: 1fr;
  }

  .home-hero {
    padding: 20px;
  }
}
</style>
