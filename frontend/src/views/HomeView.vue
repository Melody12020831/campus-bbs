<template>
  <section class="home-view">
    <div class="home-hero panel">
      <p class="panel-kicker">Campus BBS</p>
      <h1>欢迎回到校园论坛</h1>
      <p class="home-subtitle">浏览板块、发现热帖、参与校园讨论。</p>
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
        <CampusPulse />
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

    <GuidedTour :open="showTour" @close="finishTour" />
  </section>
</template>

/**
 * 首页：英雄区域、活跃版块、热门帖子与校园脉搏
 */
<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { usePostStore } from '../stores/post'
import BoardCard from '../components/board/BoardCard.vue'
import CampusPulse from '../components/pulse/CampusPulse.vue'
import GuidedTour from '../components/tour/GuidedTour.vue'

const postStore = usePostStore()
const hotTab = ref('week')
const boardsLoading = ref(true)
const hotLoading = ref(true)
const showTour = ref(false)

onMounted(async () => {
  if (localStorage.getItem('campus-bbs.tour-pending') === 'true') {
    showTour.value = true
  }
  postStore.boardsLoaded = false
  postStore.hotLoadedPeriods = {}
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
  await postStore.fetchHotPosts(tab, true)
  hotLoading.value = false
}

function finishTour() {
  showTour.value = false
  localStorage.removeItem('campus-bbs.tour-pending')
}
</script>

<style scoped>
.home-view {
  display: grid;
  gap: var(--space-8);
}

.home-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: end;
  gap: var(--space-8);
  min-height: 280px;
  padding: var(--space-12);
  background: var(--color-bg);
  border-color: var(--color-divider);
}

.home-hero h1 {
  max-width: 760px;
  margin: 0 0 var(--space-3);
  font-size: clamp(2.3rem, 4vw + 1rem, 4rem);
  font-weight: 400;
  letter-spacing: 3px;
  line-height: var(--leading-tight);
  text-transform: uppercase;
}

.home-subtitle {
  margin: 0;
  color: var(--color-text-secondary);
  font-family: var(--font-reading);
  font-size: var(--text-lg);
  line-height: var(--leading-normal);
}

.home-actions {
  display: flex;
  gap: var(--space-3);
  flex-wrap: wrap;
  flex-shrink: 0;
  justify-content: flex-end;
}

.home-layout {
  display: grid;
  grid-template-columns: 1fr minmax(280px, 360px);
  gap: var(--space-6);
  align-items: start;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
}

.section-header h2 {
  margin: 0;
  font-size: var(--text-lg);
  font-weight: 400;
  letter-spacing: 1.4px;
  text-transform: uppercase;
}

.text-link {
  font-size: 0.88rem;
  color: var(--color-link);
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1.6px;
}

.text-link:hover {
  text-decoration: underline;
}

.home-cards {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-4);
}

.home-sidebar {
  display: grid;
  gap: var(--space-4);
  align-content: start;
}

.hot-posts-panel {
  padding: var(--space-6);
  background: var(--color-surface);
}

.tab-switcher {
  display: flex;
  gap: 4px;
}

.tab-switcher button {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-full);
  padding: var(--space-1) var(--space-3);
  font-size: 0.82rem;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1.4px;
  background: transparent;
  color: var(--color-text-muted);
  cursor: pointer;
  transition: all 0.18s ease;
}

.tab-switcher button.active {
  background: var(--color-accent);
  border-color: var(--color-accent);
  color: #FFFFFF;
  box-shadow: var(--shadow-sm);
}

.tab-switcher button:hover:not(.active) {
  border-color: var(--color-accent);
  color: var(--color-accent);
}

.hot-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: var(--space-3);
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
  border-radius: var(--radius-full);
  font-size: 0.78rem;
  font-family: var(--font-mono);
  font-weight: 400;
  background: var(--color-surface-raised);
  color: var(--color-text-muted);
}

.hot-rank.top {
  background: var(--color-accent);
  color: #FFFFFF;
}

.hot-title {
  font-size: 0.9rem;
  font-weight: 400;
  color: var(--color-text-primary);
  line-height: 1.4;
  text-decoration: none;
}

.hot-title:hover {
  color: var(--color-link);
}

.loading-text, .empty-text {
  font-size: 0.9rem;
  color: var(--color-text-secondary);
  padding: 12px 0;
}

@media (max-width: 1024px) {
  .home-layout {
    grid-template-columns: 1fr;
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
    grid-template-columns: 1fr;
    align-items: stretch;
    padding: var(--space-5);
    min-height: 240px;
  }

  .home-actions {
    justify-content: flex-start;
  }
}
</style>
