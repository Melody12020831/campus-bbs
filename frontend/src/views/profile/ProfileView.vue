<template>
  <section class="profile-page">
    <!-- Profile Hero -->
    <div class="profile-hero panel">
      <div class="hero-bg"></div>
      <div class="hero-body">
        <div class="avatar-area">
          <div class="avatar-circle">
            <img v-if="userStore.user?.avatar" :src="userStore.user.avatar" alt="头像" class="avatar-img" />
            <span v-else class="avatar-initials">{{ userStore.avatarLabel }}</span>
          </div>
        </div>
        <div class="hero-info-row">
          <div class="hero-info">
            <h1 class="hero-name">{{ userStore.displayName }}</h1>
            <div class="hero-meta">
              <span v-if="userStore.user?.student_id" class="meta-chip">{{ userStore.user.student_id }}</span>
              <span v-if="userStore.user?.department" class="meta-chip">{{ userStore.user.department }}</span>
              <span v-if="userStore.user?.enrollment_year" class="meta-chip">{{ userStore.user.enrollment_year }} 级</span>
              <span class="meta-chip role-chip">{{ roleLabel }}</span>
            </div>
            <p v-if="userStore.user?.signature" class="hero-sig">{{ userStore.user.signature }}</p>
            <p v-else class="hero-sig placeholder-sig">这个人很懒，什么都没写…</p>
          </div>
          <button class="secondary-button edit-profile-btn" type="button" @click="editingProfile = true">
            ✏️ 编辑资料
          </button>
        </div>
      </div>
    </div>

    <!-- Stats -->
    <div class="stats-row">
      <div class="stat-item panel" @click="switchTab('posts')">
        <strong>{{ myPostsCount }}</strong>
        <span>帖子</span>
      </div>
      <div class="stat-item panel" @click="switchTab('following')">
        <strong>{{ followingList.length }}</strong>
        <span>关注</span>
      </div>
      <div class="stat-item panel" @click="switchTab('followers')">
        <strong>{{ followersList.length }}</strong>
        <span>粉丝</span>
      </div>
      <div class="stat-item panel">
        <strong>{{ levelName }}</strong>
        <span>等级</span>
      </div>
    </div>

    <!-- Tab Bar -->
    <nav class="tab-bar panel">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        type="button"
        class="tab-btn"
        :class="{ active: activeTab === tab.key }"
        @click="switchTab(tab.key)"
      >
        {{ tab.label }}
        <span v-if="tab.key === 'drafts' && draftsCount > 0" class="tab-badge">{{ draftsCount }}</span>
      </button>
    </nav>

    <!-- Tab Content -->
    <div class="tab-content">
      <!-- My Posts -->
      <div v-if="activeTab === 'posts'" class="content-section">
        <div v-if="loadingPosts" class="empty-state panel">
          <div class="loading-spinner"></div>
          <span>加载中…</span>
        </div>
        <div v-else-if="!myPosts.length" class="empty-state panel">
          <span class="empty-icon">📝</span>
          <p>还没有发过帖子</p>
          <RouterLink class="primary-button" :to="{ name: 'post-create' }">发布第一篇</RouterLink>
        </div>
        <template v-else>
          <article v-for="post in myPosts" :key="post.id" class="post-item panel" @click="goToPost(post)">
            <div class="post-badges">
              <span v-if="post.is_pinned" class="post-badge pin-badge">置顶</span>
              <span v-if="post.is_featured" class="post-badge feat-badge">精华</span>
              <span v-if="post.is_anonymous" class="post-badge anon-badge">匿名</span>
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
      </div>

      <!-- Drafts -->
      <div v-if="activeTab === 'drafts'" class="content-section">
        <div v-if="loadingDrafts" class="empty-state panel">
          <div class="loading-spinner"></div>
          <span>加载中…</span>
        </div>
        <div v-else-if="!myDrafts.length" class="empty-state panel">
          <span class="empty-icon">📄</span>
          <p>没有保存的草稿</p>
        </div>
        <template v-else>
          <article v-for="draft in myDrafts" :key="draft.id" class="post-item draft-item panel">
            <div class="post-badges">
              <span class="post-badge draft-badge">草稿</span>
            </div>
            <h3 class="post-title">{{ draft.title || '无标题草稿' }}</h3>
            <p class="post-excerpt">{{ draft.excerpt }}</p>
            <div class="post-meta">
              <span>{{ formatDate(draft.updated_at) }}</span>
            </div>
            <div class="draft-actions">
              <RouterLink class="secondary-button sm-btn" :to="{ name: 'post-edit', params: { id: draft.id } }">
                继续编辑
              </RouterLink>
              <button class="secondary-button sm-btn danger-btn" type="button" @click.stop="handleDeleteDraft(draft)">
                删除
              </button>
            </div>
          </article>
        </template>
      </div>

      <!-- Favorites -->
      <div v-if="activeTab === 'favorites'" class="content-section">
        <div v-if="loadingFavorites" class="empty-state panel">
          <div class="loading-spinner"></div>
          <span>加载中…</span>
        </div>
        <div v-else-if="!favorites.length" class="empty-state panel">
          <span class="empty-icon">⭐</span>
          <p>还没有收藏的帖子</p>
        </div>
        <template v-else>
          <article v-for="fav in favorites" :key="fav.id" class="fav-item panel">
            <div class="fav-body" @click="router.push(`/post/${fav.post}`)">
              <h3>{{ fav.post_title || `帖子 #${fav.post}` }}</h3>
              <span class="fav-date">{{ formatDate(fav.created_at) }} 收藏</span>
            </div>
            <button class="icon-button ghost" title="取消收藏" @click="handleRemoveFavorite(fav)">✕</button>
          </article>
        </template>
      </div>

      <!-- Following -->
      <div v-if="activeTab === 'following'" class="content-section">
        <div v-if="loadingFollowing" class="empty-state panel">
          <div class="loading-spinner"></div>
          <span>加载中…</span>
        </div>
        <div v-else-if="!followingList.length" class="empty-state panel">
          <span class="empty-icon">👥</span>
          <p>还没有关注的人</p>
        </div>
        <div v-else class="user-grid">
          <article v-for="user in followingList" :key="user.id" class="user-card panel" @click="goToUser(user.id)">
            <span class="user-avatar-sm">{{ avatarInitials(user) }}</span>
            <div class="user-card-info">
              <strong>{{ user.nickname || user.username }}</strong>
              <small>@{{ user.username }}</small>
            </div>
            <button class="secondary-button sm-btn" type="button" @click.stop="handleUnfollow(user.id)">
              取消关注
            </button>
          </article>
        </div>
      </div>

      <!-- Followers -->
      <div v-if="activeTab === 'followers'" class="content-section">
        <div v-if="loadingFollowers" class="empty-state panel">
          <div class="loading-spinner"></div>
          <span>加载中…</span>
        </div>
        <div v-else-if="!followersList.length" class="empty-state panel">
          <span class="empty-icon">🙌</span>
          <p>还没有粉丝</p>
        </div>
        <div v-else class="user-grid">
          <article v-for="user in followersList" :key="user.id" class="user-card panel" @click="goToUser(user.id)">
            <span class="user-avatar-sm">{{ avatarInitials(user) }}</span>
            <div class="user-card-info">
              <strong>{{ user.nickname || user.username }}</strong>
              <small>@{{ user.username }}</small>
            </div>
          </article>
        </div>
      </div>

      <!-- Points History -->
      <div v-if="activeTab === 'points'" class="content-section">
        <div v-if="loadingPoints" class="empty-state panel">
          <div class="loading-spinner"></div>
          <span>加载中…</span>
        </div>
        <div v-else-if="!pointsHistory.length" class="empty-state panel">
          <span class="empty-icon">🏆</span>
          <p>暂无积分记录</p>
        </div>
        <div v-else class="points-list panel">
          <div v-for="record in pointsHistory" :key="record.id" class="points-row">
            <div class="points-info">
              <strong>{{ record.reason || '积分变动' }}</strong>
              <small>{{ formatDate(record.created_at) }}</small>
            </div>
            <span class="points-amount" :class="record.amount >= 0 ? 'positive' : 'negative'">
              {{ record.amount >= 0 ? '+' : '' }}{{ record.amount }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Edit Profile Dialog -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div v-if="editingProfile" class="modal-backdrop" @click.self="editingProfile = false">
          <div class="modal-card edit-modal">
            <div class="modal-header">
              <div>
                <p class="modal-eyebrow">Profile</p>
                <h3>编辑个人资料</h3>
              </div>
              <button class="icon-button ghost" type="button" @click="editingProfile = false">✕</button>
            </div>
            <form class="modal-body edit-form" @submit.prevent="handleSaveProfile">
              <div class="avatar-edit-row">
                <label class="avatar-upload-area">
                  <img v-if="avatarPreview" :src="avatarPreview" alt="预览" class="avatar-preview-img" />
                  <span v-else class="avatar-circle-sm">{{ userStore.avatarLabel }}</span>
                  <input type="file" accept="image/*" class="hidden-input" @change="handleAvatarChange" />
                  <span class="avatar-upload-hint">点击更换头像</span>
                </label>
              </div>

              <label>
                <span>昵称</span>
                <input v-model="editForm.nickname" type="text" placeholder="设置一个昵称" maxlength="50" />
              </label>
              <label>
                <span>个性签名</span>
                <textarea v-model="editForm.signature" placeholder="介绍一下自己吧" maxlength="200" rows="3"></textarea>
              </label>
              <div class="form-grid-2">
                <label>
                  <span>院系</span>
                  <input v-model="editForm.department" type="text" placeholder="所在院系" />
                </label>
                <label>
                  <span>入学年份</span>
                  <input v-model.number="editForm.enrollment_year" type="number" placeholder="如 2023" min="2000" max="2030" />
                </label>
              </div>
              <div class="form-actions">
                <button class="secondary-button" type="button" @click="editingProfile = false">取消</button>
                <button class="primary-button" type="submit" :disabled="savingProfile">保存修改</button>
              </div>
            </form>
          </div>
        </div>
      </Transition>
    </Teleport>
  </section>
</template>

/**
 * 个人主页：资料编辑、帖子历史和收藏列表
 */
<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { deletePost, fetchPosts } from '../../api/post'
import { fetchHistory, fetchLevel } from '../../api/reputation'
import { fetchFavorites, removeFavorite, toggleFollow } from '../../api/interaction'
import client from '../../api/client'
import { useAppStore } from '../../stores/app'
import { useUserStore } from '../../stores/user'
import { formatDate } from '../../utils/format'

const appStore = useAppStore()
const userStore = useUserStore()
const route = useRoute()
const router = useRouter()

const tabs = [
  { key: 'posts', label: '我的帖子' },
  { key: 'drafts', label: '草稿箱' },
  { key: 'favorites', label: '我的收藏' },
  { key: 'following', label: '关注' },
  { key: 'followers', label: '粉丝' },
  { key: 'points', label: '积分明细' },
]

const activeTab = ref(route.query.tab || 'posts')
const editingProfile = ref(false)
const savingProfile = ref(false)
const avatarFile = ref(null)
const avatarPreview = ref(null)

const myPosts = ref([])
const myPostsCount = ref(0)
const postsNextPage = ref(null)
const postsPage = ref(1)
const loadingPosts = ref(false)

const myDrafts = ref([])
const draftsCount = ref(0)
const loadingDrafts = ref(false)

const favorites = ref([])
const loadingFavorites = ref(false)

const followingList = ref([])
const loadingFollowing = ref(false)

const followersList = ref([])
const loadingFollowers = ref(false)

const pointsHistory = ref([])
const loadingPoints = ref(false)

const levelInfo = ref(null)

const editForm = ref({
  nickname: '',
  signature: '',
  department: '',
  enrollment_year: null,
})

const roleLabel = computed(() => {
  const r = userStore.user?.role
  if (r === 'admin') return '管理员'
  if (r === 'moderator') return '版主'
  return '用户'
})

const levelName = computed(() => levelInfo.value?.name || levelInfo.value?.title || '—')

function avatarInitials(user) {
  const s = user.nickname || user.username || '?'
  return s.charAt(0).toUpperCase()
}

/** 切换到指定标签页 */
function switchTab(key) {
  activeTab.value = key
  router.replace({ query: { ...route.query, tab: key } })
}

watch(activeTab, (tab) => {
  if (tab === 'posts' && !myPosts.value.length && !loadingPosts.value) loadMyPosts()
  if (tab === 'drafts' && !myDrafts.value.length && !loadingDrafts.value) loadMyDrafts()
  if (tab === 'favorites' && !favorites.value.length && !loadingFavorites.value) loadFavorites()
  if (tab === 'following' && !followingList.value.length && !loadingFollowing.value) loadFollowing()
  if (tab === 'followers' && !followersList.value.length && !loadingFollowers.value) loadFollowers()
  if (tab === 'points' && !pointsHistory.value.length && !loadingPoints.value) loadPoints()
}, { immediate: true })

onMounted(async () => {
  loadMyPosts()
  loadLevel()
  loadFollowing()
  loadFollowers()
})

/** 加载当前用户的帖子列表（支持分页） */
async function loadMyPosts(page = 1) {
  if (!userStore.user?.id) return
  loadingPosts.value = true
  try {
    const data = await fetchPosts({ author: userStore.user.id, is_draft: 'false', page })
    const results = data?.results || (Array.isArray(data) ? data : [])
    if (page === 1) {
      myPosts.value = results
    } else {
      myPosts.value = [...myPosts.value, ...results]
    }
    myPostsCount.value = data?.count || results.length
    postsNextPage.value = data?.next || null
    postsPage.value = page
  } catch (err) {
    appStore.pushToast(err?.message || '帖子加载失败', 'error')
  } finally {
    loadingPosts.value = false
  }
}

/** 加载更多帖子（追加分页） */
function loadMorePosts() {
  loadMyPosts(postsPage.value + 1)
}

/** 加载当前用户的草稿列表 */
async function loadMyDrafts() {
  if (!userStore.user?.id) return
  loadingDrafts.value = true
  try {
    const data = await fetchPosts({ author: userStore.user.id, is_draft: 'true' })
    myDrafts.value = data?.results || (Array.isArray(data) ? data : [])
    draftsCount.value = data?.count || myDrafts.value.length
  } catch (err) {
    appStore.pushToast(err?.message || '草稿加载失败', 'error')
  } finally {
    loadingDrafts.value = false
  }
}

/** 加载当前用户的收藏列表 */
async function loadFavorites() {
  loadingFavorites.value = true
  try {
    const data = await fetchFavorites({ page_size: 100 })
    favorites.value = Array.isArray(data) ? data : data?.results || []
  } catch (err) {
    appStore.pushToast(err?.message || '收藏加载失败', 'error')
  } finally {
    loadingFavorites.value = false
  }
}

/** 加载关注列表 */
async function loadFollowing() {
  loadingFollowing.value = true
  try {
    const resp = await client.get('/interactions/following/')
    followingList.value = Array.isArray(resp) ? resp : resp?.results || []
  } catch {
    followingList.value = []
  } finally {
    loadingFollowing.value = false
  }
}

/** 加载粉丝列表 */
async function loadFollowers() {
  loadingFollowers.value = true
  try {
    const resp = await client.get('/interactions/followers/')
    followersList.value = Array.isArray(resp) ? resp : resp?.results || []
  } catch {
    followersList.value = []
  } finally {
    loadingFollowers.value = false
  }
}

/** 加载积分明细记录 */
async function loadPoints() {
  loadingPoints.value = true
  try {
    const data = await fetchHistory()
    pointsHistory.value = data?.results || (Array.isArray(data) ? data : [])
  } catch {
    pointsHistory.value = []
  } finally {
    loadingPoints.value = false
  }
}

/** 加载当前用户的声望等级 */
async function loadLevel() {
  try {
    levelInfo.value = await fetchLevel()
  } catch {
    levelInfo.value = null
  }
}

/** 跳转到帖子详情页 */
function goToPost(post) {
  router.push(`/post/${post.id}`)
}

/** 跳转到用户主页 */
function goToUser(userId) {
  router.push({ name: 'user-profile', params: { id: userId } })
}

/** 删除指定草稿 */
async function handleDeleteDraft(draft) {
  if (!confirm('确定删除此草稿？')) return
  try {
    await deletePost(draft.id)
    myDrafts.value = myDrafts.value.filter(d => d.id !== draft.id)
    draftsCount.value = Math.max(0, draftsCount.value - 1)
    appStore.pushToast('草稿已删除', 'success')
  } catch (err) {
    appStore.pushToast(err?.message || '删除失败', 'error')
  }
}

/** 取消收藏 */
async function handleRemoveFavorite(fav) {
  try {
    await removeFavorite(fav.id)
    favorites.value = favorites.value.filter(f => f.id !== fav.id)
    appStore.pushToast('已取消收藏', 'info')
  } catch (err) {
    appStore.pushToast(err?.message || '操作失败', 'error')
  }
}

/** 取消关注指定用户 */
async function handleUnfollow(userId) {
  try {
    await toggleFollow(userId)
    followingList.value = followingList.value.filter(u => u.id !== userId)
    appStore.pushToast('已取消关注', 'info')
  } catch (err) {
    appStore.pushToast(err?.message || '操作失败', 'error')
  }
}

watch(editingProfile, (open) => {
  if (open) {
    editForm.value = {
      nickname: userStore.user?.nickname || '',
      signature: userStore.user?.signature || '',
      department: userStore.user?.department || '',
      enrollment_year: userStore.user?.enrollment_year || null,
    }
    avatarFile.value = null
    avatarPreview.value = userStore.user?.avatar || null
  }
})

/** 处理头像文件选择，生成预览 URL */
function handleAvatarChange(e) {
  const file = e.target.files?.[0]
  if (!file) return
  avatarFile.value = file
  avatarPreview.value = URL.createObjectURL(file)
}

/** 保存个人资料编辑（支持头像上传） */
async function handleSaveProfile() {
  savingProfile.value = true
  try {
    let profile
    if (avatarFile.value) {
      const fd = new FormData()
      fd.append('avatar', avatarFile.value)
      Object.entries(editForm.value).forEach(([k, v]) => {
        if (v !== null && v !== undefined && v !== '') fd.append(k, v)
      })
      profile = await client.put('/auth/me/', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
    } else {
      profile = await userStore.updateProfile(editForm.value)
    }
    userStore.user = profile
    editingProfile.value = false
    appStore.pushToast('资料更新成功', 'success')
  } catch (err) {
    appStore.pushToast(err?.message || '更新失败', 'error')
  } finally {
    savingProfile.value = false
  }
}
</script>

<style scoped>
.profile-page {
  display: grid;
  gap: 16px;
  max-width: 960px;
  margin: 0 auto;
}

/* ===== Hero — fixed layout to prevent overlap ===== */
.profile-hero {
  position: relative;
  overflow: hidden;
  padding: 0;
}

.hero-bg {
  height: 160px;
  background: var(--color-bg);
  border-bottom: 1px solid var(--color-divider);
}

.hero-body {
  padding: 0 28px 28px;
}

.avatar-area {
  margin-top: -50px;
  margin-bottom: 18px;
}

.avatar-circle {
  width: 100px;
  height: 100px;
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
  font-size: 2.2rem;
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
  margin: 0 0 10px;
  font-size: 1.6rem;
  font-weight: 400;
  letter-spacing: 2px;
  line-height: 1.2;
  text-transform: uppercase;
}

.hero-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
}

.meta-chip {
  padding: 4px 12px;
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
  font-size: 0.92rem;
  line-height: 1.5;
}

.placeholder-sig {
  font-style: italic;
  opacity: 0.6;
}

.edit-profile-btn {
  flex-shrink: 0;
}

/* ===== Stats ===== */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.stat-item {
  display: grid;
  place-items: center;
  gap: 4px;
  padding: 18px 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.stat-item:hover {
  border-color: var(--accent);
  transform: none;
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

/* ===== Tabs ===== */
.tab-bar {
  display: flex;
  gap: 4px;
  padding: 6px;
  overflow-x: auto;
}

.tab-btn {
  position: relative;
  border: none;
  background: transparent;
  padding: 10px 16px;
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 0.92rem;
  letter-spacing: 1px;
  color: var(--text-secondary);
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.tab-btn:hover {
  color: var(--accent);
  background: color-mix(in srgb, var(--color-accent), transparent 94%);
}

.tab-btn.active {
  color: var(--accent);
  background: var(--color-accent-light);
}

.tab-badge {
  min-width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  padding: 0 5px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-family: var(--font-mono);
  font-weight: 400;
  color: #FFFFFF;
  background: var(--accent);
}

/* ===== Content ===== */
.content-section {
  display: grid;
  gap: 12px;
}

.empty-state {
  display: grid;
  place-items: center;
  gap: 12px;
  min-height: 240px;
  padding: 40px;
  text-align: center;
  color: var(--text-secondary);
}

.empty-icon {
  font-size: 2.4rem;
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

.pin-badge { background: transparent; color: var(--accent); }
.feat-badge { background: transparent; color: var(--color-warm); }
.anon-badge { background: transparent; color: var(--text-secondary); }
.draft-badge { background: transparent; color: var(--danger); }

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

.draft-actions {
  display: flex;
  gap: 8px;
  margin-top: 4px;
}

.sm-btn {
  min-height: 34px;
  padding: 0 12px;
  font-size: 0.85rem;
}

.danger-btn {
  color: var(--danger);
  border-color: rgba(220, 38, 38, 0.2);
}

.danger-btn:hover {
  background: rgba(220, 38, 38, 0.06);
  border-color: var(--danger);
}

.load-more {
  display: grid;
  place-items: center;
  padding: 12px 0;
}

/* Favorites */
.fav-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 20px;
  transition: all 0.2s ease;
}

.fav-item:hover {
  border-color: var(--accent);
}

.fav-body {
  flex: 1;
  min-width: 0;
  cursor: pointer;
  display: grid;
  gap: 4px;
}

.fav-body h3 {
  margin: 0;
  font-size: 1rem;
}

.fav-date {
  font-size: 0.82rem;
  color: var(--text-secondary);
}

/* User grid */
.user-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}

.user-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.user-card:hover {
  border-color: var(--accent);
}

.user-avatar-sm {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  background: var(--color-accent);
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 1rem;
  color: #FFFFFF;
  flex-shrink: 0;
}

.user-card-info {
  flex: 1;
  min-width: 0;
  display: grid;
  gap: 2px;
}

.user-card-info strong { font-size: 0.95rem; }
.user-card-info small { color: var(--text-secondary); font-size: 0.82rem; }

/* Points */
.points-list {
  padding: 8px 0;
}

.points-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 14px 20px;
  border-bottom: 1px solid var(--border);
}

.points-row:last-child {
  border-bottom: none;
}

.points-info {
  display: grid;
  gap: 2px;
}

.points-info strong { font-size: 0.95rem; }
.points-info small { color: var(--text-secondary); font-size: 0.82rem; }

.points-amount {
  font-size: 1.1rem;
  font-family: var(--font-mono);
  font-weight: 400;
  font-variant-numeric: tabular-nums;
}

.points-amount.positive { color: var(--success); }
.points-amount.negative { color: var(--danger); }

/* ===== Edit Modal ===== */
.edit-modal {
  width: min(92vw, 520px);
}

.edit-form {
  display: grid;
  gap: 18px;
}

.edit-form label {
  display: grid;
  gap: 8px;
}

.edit-form label span {
  font-weight: 500;
  font-size: 0.95rem;
  color: var(--text-secondary);
}

.avatar-edit-row {
  display: grid;
  place-items: center;
}

.avatar-upload-area {
  display: grid;
  place-items: center;
  gap: 8px;
  cursor: pointer;
}

.avatar-preview-img {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid var(--border);
}

.avatar-circle-sm {
  width: 80px;
  height: 80px;
  display: grid;
  place-items: center;
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  background: var(--color-accent);
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 1.6rem;
  color: #FFFFFF;
}

.avatar-upload-hint {
  font-size: 0.82rem;
  color: var(--accent);
  font-weight: 500;
}

.hidden-input {
  display: none;
}

/* ===== Responsive ===== */
@media (max-width: 720px) {
  .hero-body {
    padding: 0 20px 20px;
  }

  .avatar-area {
    display: grid;
    place-items: center;
    margin-top: -44px;
    margin-bottom: 14px;
  }

  .hero-info-row {
    flex-direction: column;
    align-items: stretch;
    text-align: center;
  }

  .hero-meta {
    justify-content: center;
  }

  .edit-profile-btn {
    width: 100%;
  }

  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .tab-bar {
    padding: 4px;
    gap: 2px;
  }

  .tab-btn {
    padding: 8px 12px;
    font-size: 0.85rem;
  }

  .user-grid {
    grid-template-columns: 1fr;
  }
}
</style>
