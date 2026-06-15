<template>
  <section class="user-page">
    <!-- Loading -->
    <div v-if="loading" class="user-loading panel">
      <div class="loading-spinner"></div>
      <span class="loading-text">加载用户信息…</span>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="user-loading panel">
      <span class="empty-icon">😕</span>
      <p>{{ error }}</p>
      <button class="secondary-button" type="button" @click="loadUser">重新加载</button>
    </div>

    <template v-else-if="userInfo">
      <!-- User Hero -->
      <div class="user-hero panel">
        <div class="hero-bg"></div>
        <div class="hero-body">
          <div class="avatar-area">
            <span class="avatar-circle">
              <img v-if="userInfo.avatar" :src="userInfo.avatar" alt="头像" class="avatar-img" />
              <span v-else class="avatar-initials">{{ initials }}</span>
            </span>
          </div>
          <div class="hero-info-row">
            <div class="hero-info">
              <h1 class="hero-name">{{ userInfo.nickname || userInfo.username }}</h1>
              <div class="hero-meta">
                <span v-if="userInfo.department" class="meta-chip">{{ userInfo.department }}</span>
                <span v-if="userInfo.enrollment_year" class="meta-chip">{{ userInfo.enrollment_year }} 级</span>
                <span class="meta-chip role-chip">{{ roleLabel }}</span>
              </div>
              <p v-if="userInfo.signature" class="hero-sig">{{ userInfo.signature }}</p>
            </div>
            <button
              v-if="!isSelf"
              type="button"
              class="follow-button"
              :class="{ following: isFollowing }"
              @click="handleToggleFollow"
            >
              {{ isFollowing ? '已关注' : '+ 关注' }}
            </button>
            <RouterLink v-else class="secondary-button" :to="{ name: 'profile' }">
              我的主页
            </RouterLink>
          </div>
        </div>
      </div>

      <!-- Stats -->
      <div class="stats-row">
        <div class="stat-item panel">
          <strong>{{ postsCount }}</strong>
          <span>帖子</span>
        </div>
        <div class="stat-item panel">
          <strong>{{ followersCount }}</strong>
          <span>粉丝</span>
        </div>
      </div>

      <!-- Posts -->
      <div class="section-header">
        <h2>Ta 的帖子</h2>
      </div>

      <div v-if="loadingPosts" class="empty-state panel">
        <div class="loading-spinner"></div>
        <span>加载中…</span>
      </div>
      <div v-else-if="!posts.length" class="empty-state panel">
        <span class="empty-icon">📭</span>
        <p>Ta 还没有发过帖子</p>
      </div>
      <template v-else>
        <article v-for="post in posts" :key="post.id" class="post-item panel" @click="goToPost(post)">
          <div class="post-badges">
            <span v-if="post.is_pinned" class="post-badge pin-badge">置顶</span>
            <span v-if="post.is_featured" class="post-badge feat-badge">精华</span>
          </div>
          <h3 class="post-title">{{ post.title }}</h3>
          <p class="post-excerpt">{{ post.excerpt }}</p>
          <div class="post-meta">
            <span v-if="post.board">{{ post.board.name }}</span>
            <span>{{ formatDate(post.created_at) }}</span>
            <span>{{ post.view_count }} 浏览</span>
            <span>{{ post.comment_count }} 评论</span>
          </div>
        </article>
        <div v-if="postsNextPage" class="load-more">
          <button class="secondary-button" type="button" :disabled="loadingPosts" @click="loadMorePosts">
            加载更多
          </button>
        </div>
      </template>
    </template>
  </section>
</template>

/**
 * 用户中心：个人信息概览
 */
<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { fetchPosts, fetchUserProfile } from '../../api/post'
import { useAppStore } from '../../stores/app'
import { useUserStore } from '../../stores/user'
import { useInteractionStore } from '../../stores/interaction'
import { formatDate } from '../../utils/format'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()
const interactionStore = useInteractionStore()

const loading = ref(true)
const error = ref(null)
const userInfo = ref(null)

const posts = ref([])
const postsCount = ref(0)
const postsNextPage = ref(null)
const postsPage = ref(1)
const loadingPosts = ref(false)
const followersCount = ref(0)

const userId = computed(() => Number(route.params.id))
const isSelf = computed(() => userStore.user?.id === userId.value)
const isFollowing = computed(() => Boolean(interactionStore.followMap[userId.value]))

const initials = computed(() => {
  const s = userInfo.value?.nickname || userInfo.value?.username || '?'
  return s.charAt(0).toUpperCase()
})

const roleLabel = computed(() => {
  const r = userInfo.value?.role
  if (r === 'admin') return '管理员'
  if (r === 'moderator') return '版主'
  return '用户'
})

watch(() => route.params.id, () => {
  if (route.name === 'user-profile') {
    loadUser()
  }
})

onMounted(() => {
  loadUser()
})

async function loadUser() {
  loading.value = true
  error.value = null
  try {
    userInfo.value = await fetchUserProfile(userId.value)
    loadUserPosts()
    loadFollowerCount()
  } catch (err) {
    error.value = err?.message || '用户信息加载失败'
  } finally {
    loading.value = false
  }
}

async function loadUserPosts(page = 1) {
  loadingPosts.value = true
  try {
    const data = await fetchPosts({ author: userId.value, is_draft: 'false', page })
    const results = data?.results || (Array.isArray(data) ? data : [])
    if (page === 1) {
      posts.value = results
    } else {
      posts.value = [...posts.value, ...results]
    }
    postsCount.value = data?.count || results.length
    postsNextPage.value = data?.next || null
    postsPage.value = page
  } catch {
    posts.value = []
  } finally {
    loadingPosts.value = false
  }
}

function loadMorePosts() {
  loadUserPosts(postsPage.value + 1)
}

async function loadFollowerCount() {
  try {
    const { default: client } = await import('../../api/client')
    const resp = await client.get('/interactions/followers/')
    followersCount.value = Array.isArray(resp) ? resp.length : 0
  } catch {
    followersCount.value = 0
  }
}

async function handleToggleFollow() {
  try {
    await interactionStore.toggleFollowStatus(userId.value)
  } catch (err) {
    appStore.pushToast(err?.message || '操作失败', 'error')
  }
}

function goToPost(post) {
  router.push(`/post/${post.id}`)
}
</script>

<style scoped>
.user-page {
  display: grid;
  gap: 16px;
  max-width: 800px;
  margin: 0 auto;
}

.user-loading {
  display: grid;
  place-items: center;
  gap: 12px;
  min-height: 300px;
  padding: 40px;
}

.empty-icon {
  font-size: 2.4rem;
}

/* Hero — uses stacked layout to prevent text/gradient overlap */
.user-hero {
  position: relative;
  overflow: hidden;
  padding: 0;
}

.hero-bg {
  height: 140px;
  background: var(--color-bg);
  border-bottom: 1px solid var(--color-divider);
}

.hero-body {
  padding: 0 28px 24px;
}

.avatar-area {
  margin-top: -44px;
  margin-bottom: 16px;
}

.avatar-circle {
  width: 88px;
  height: 88px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  border: 1px solid var(--color-divider);
  background: var(--color-accent);
  box-shadow: none;
  overflow: hidden;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-initials {
  font-size: 1.8rem;
  font-family: var(--font-mono);
  font-weight: 400;
  color: #FFFFFF;
}

.hero-info-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.hero-info {
  flex: 1;
  min-width: 0;
}

.hero-name {
  margin: 0 0 8px;
  font-size: 1.4rem;
  font-weight: 400;
  letter-spacing: 2px;
  text-transform: uppercase;
}

.hero-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 8px;
}

.meta-chip {
  padding: 3px 10px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-full);
  background: transparent;
  font-family: var(--font-mono);
  font-size: 0.82rem;
  color: var(--text-secondary);
  font-weight: 400;
  letter-spacing: 1px;
}

.role-chip {
  background: var(--color-accent-light);
  color: var(--accent);
}

.hero-sig {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.follow-button {
  flex-shrink: 0;
  border: 1px solid var(--accent);
  padding: 10px 24px;
  border-radius: var(--radius-full);
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 0.95rem;
  letter-spacing: 1.6px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: #FFFFFF;
  background: var(--accent);
  box-shadow: none;
}

.follow-button:hover {
  background: var(--accent-strong);
  box-shadow: none;
}

.follow-button.following {
  background: var(--surface-card);
  color: var(--text-secondary);
  border: 1px solid var(--border);
  box-shadow: none;
}

.follow-button.following:hover {
  color: var(--danger);
  border-color: rgba(220, 38, 38, 0.3);
  background: rgba(220, 38, 38, 0.04);
}

/* Stats */
.stats-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.stat-item {
  display: grid;
  place-items: center;
  gap: 4px;
  padding: 18px 12px;
}

.stat-item strong {
  font-size: 1.4rem;
  font-family: var(--font-mono);
  font-weight: 400;
  color: var(--text-primary);
}

.stat-item span {
  font-size: 0.82rem;
  color: var(--text-secondary);
}

/* Section */
.section-header {
  padding: 4px 0;
}

.section-header h2 {
  margin: 0;
  font-size: 1.15rem;
  font-weight: 400;
  letter-spacing: 1.4px;
  text-transform: uppercase;
}

/* Post items */
.post-item {
  padding: 20px;
  display: grid;
  gap: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.post-item:hover {
  border-color: var(--accent);
}

.post-badges {
  display: flex;
  gap: 6px;
}

.post-badge {
  padding: 2px 8px;
  border: 1px solid currentColor;
  border-radius: var(--radius-full);
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 400;
  letter-spacing: 1px;
}

.pin-badge {
  background: transparent;
  color: var(--accent);
}

.feat-badge {
  background: transparent;
  color: var(--color-warm);
}

.post-title {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 400;
}

.post-excerpt {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.9rem;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.post-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  font-size: 0.82rem;
  font-family: var(--font-mono);
  letter-spacing: 1px;
  color: var(--text-secondary);
}

.load-more {
  display: grid;
  place-items: center;
  padding: 12px 0;
}

.empty-state {
  display: grid;
  place-items: center;
  gap: 12px;
  min-height: 200px;
  padding: 40px;
  text-align: center;
  color: var(--text-secondary);
}

@media (max-width: 640px) {
  .hero-body {
    padding: 0 20px 20px;
  }

  .avatar-area {
    display: grid;
    place-items: center;
    margin-top: -40px;
    margin-bottom: 12px;
  }

  .hero-info-row {
    flex-direction: column;
    align-items: stretch;
    text-align: center;
  }

  .hero-meta {
    justify-content: center;
  }

  .follow-button {
    width: 100%;
  }
}
</style>
