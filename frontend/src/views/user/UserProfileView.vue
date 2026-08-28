<template>
  <section class="user-profile-view">
    <div v-if="loading" class="loading-text">加载中...</div>
    <div v-else-if="!userProfile" class="error-text">用户不存在</div>
    <template v-else>
      <div class="profile-header panel">
        <div class="profile-avatar">{{ avatarLabel }}</div>
        <div class="profile-info">
          <h1 class="profile-name">{{ userProfile.nickname || userProfile.username }}</h1>
          <p class="profile-username">@{{ userProfile.username }}</p>
          <div class="profile-meta">
            <span>注册于 {{ formatDate(userProfile.created_at) }}</span>
          </div>
        </div>
      </div>

      <div class="profile-stats panel">
        <div class="stat-item">
          <span class="stat-value">{{ userProfile.post_count ?? 0 }}</span>
          <span class="stat-label">帖子</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ userProfile.comment_count ?? 0 }}</span>
          <span class="stat-label">评论</span>
        </div>
      </div>

      <section class="user-posts panel">
        <h2 class="section-title">他的帖子</h2>
        <div v-if="postsLoading" class="loading-text">加载中...</div>
        <div v-else-if="!posts.length" class="empty-text">暂无帖子</div>
        <div v-else class="posts-list">
          <PostCard v-for="post in posts" :key="post.id" :post="post" />
        </div>
      </section>
    </template>
  </section>
</template>

/**
 * 用户公开主页：查看他人资料和帖子
 */
<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useUserStore } from '../../stores/user'
import PostCard from '../../components/post/PostCard.vue'

const route = useRoute()
const userStore = useUserStore()
const userProfile = ref(null)
const posts = ref([])
const loading = ref(true)
const postsLoading = ref(true)

const avatarLabel = computed(() => {
  const source = userProfile.value?.nickname || userProfile.value?.username || 'U'
  return source
    .split(/\s+/)
    .map((part) => part.charAt(0))
    .join('')
    .slice(0, 2)
    .toUpperCase()
})

/** 加载用户公开资料 */
async function loadProfile() {
  loading.value = true
  const id = route.params.id
  userProfile.value = await userStore.fetchUserProfile(id)
  loading.value = false
}

/** 加载用户的帖子列表 */
async function loadPosts() {
  postsLoading.value = true
  try {
    const data = await userStore.fetchUserPosts(route.params.id)
    //兼容不同的响应格式
    posts.value = Array.isArray(data) ? data : (data.results || [])
  } catch {
    posts.value = []
  }
  postsLoading.value = false
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

onMounted(async () => {
  await loadProfile()
  if (userProfile.value) {
    await loadPosts()
  }
})
</script>

<style scoped>
.user-profile-view {
  display: grid;
  gap: 16px;
}

.profile-header {
  display: grid;
  grid-template-columns: 72px 1fr;
  gap: 20px;
  padding: 24px;
  align-items: center;
}

.profile-avatar {
  width: 72px;
  height: 72px;
  display: grid;
  place-items: center;
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  font-size: 1.4rem;
  font-family: var(--font-mono);
  font-weight: 400;
  color: #FFFFFF;
  background: var(--accent);
}

.profile-name {
  margin: 0 0 4px;
  font-size: 1.3rem;
  font-weight: 400;
  letter-spacing: 1.6px;
  text-transform: uppercase;
}

.profile-username {
  margin: 0 0 8px;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.profile-meta {
  display: flex;
  gap: 16px;
  font-size: 0.82rem;
  font-family: var(--font-mono);
  letter-spacing: 1px;
  color: var(--text-secondary);
}

.profile-stats {
  display: flex;
  gap: 24px;
  padding: 16px 24px;
}

.stat-item {
  display: grid;
  place-items: center;
}

.stat-value {
  font-size: 1.3rem;
  font-family: var(--font-mono);
  font-weight: 400;
  color: var(--text-primary);
}

.stat-label {
  font-size: 0.82rem;
  color: var(--text-secondary);
}

.user-posts {
  padding: 20px;
}

.section-title {
  margin: 0 0 14px;
  font-size: 1rem;
  font-weight: 400;
  letter-spacing: 1.4px;
  text-transform: uppercase;
}

.posts-list {
  display: grid;
  gap: 12px;
}

.loading-text, .empty-text, .error-text {
  padding: 24px 0;
  text-align: center;
  color: var(--text-secondary);
}
</style>
