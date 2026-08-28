<template>
  <div class="layout-shell">
    <header class="topbar">
      <div class="topbar-left">
        <RouterLink class="brand-link" :to="{ name: 'home' }">
          <span class="brand-mark">CB</span>
          <span class="brand-copy"><strong>Campus BBS</strong></span>
        </RouterLink>

        <nav class="top-links" :class="{ 'is-open': mobileMenuOpen }">
          <RouterLink to="/" @click="mobileMenuOpen = false">首页</RouterLink>
          <RouterLink to="/boards" @click="mobileMenuOpen = false">版面列表</RouterLink>
          <RouterLink to="/new-topics" @click="mobileMenuOpen = false">新帖</RouterLink>
          <RouterLink to="/notifications" @click="mobileMenuOpen = false">通知</RouterLink>
          <RouterLink to="/leaderboard" @click="mobileMenuOpen = false">积分榜</RouterLink>
          <RouterLink to="/guide" @click="mobileMenuOpen = false">使用文档</RouterLink>
          <RouterLink v-if="userStore.isAdmin" :to="userStore.isSuperAdmin ? '/admin/dashboard' : '/admin/posts'" @click="mobileMenuOpen = false">管理后台</RouterLink>
        </nav>
      </div>

      <div class="topbar-center">
        <form class="search-form" @submit.prevent="onSearch">
          <span class="search-icon" aria-hidden="true">⌕</span>
          <input v-model="searchQuery" type="search" placeholder="搜索帖子、板块、用户" aria-label="搜索" />
          <button class="search-button" type="submit">搜索</button>
        </form>
      </div>

      <div class="topbar-right">
        <div ref="topbarActionsRef" class="topbar-actions">
          <button
            type="button"
            class="icon-button ghost"
            :aria-label="themeStore.theme === 'dark' ? '切换到白色主题' : '切换到黑色主题'"
            :title="themeStore.theme === 'dark' ? '切换到白色主题' : '切换到黑色主题'"
            @click="themeStore.toggle()"
          >{{ themeStore.theme === 'dark' ? '☀' : '🌙' }}</button>

          <NotificationDropdown />

          <button
            v-if="userStore.isLoggedIn"
            type="button"
            class="user-chip"
            :aria-expanded="userMenuOpen"
            aria-haspopup="menu"
            @click="toggleUserMenu"
          >
            <img v-if="userStore.user?.avatar" :src="userStore.user.avatar" alt="头像" class="avatar-badge avatar-img" />
            <span v-else class="avatar-badge">{{ userStore.avatarLabel }}</span>
            <span class="user-chip-copy">
              <strong>{{ userStore.displayName }}</strong>
              <small>{{ userStore.user?.student_id || '已登录' }}</small>
            </span>
          </button>

          <RouterLink v-else class="secondary-link" to="/login">登录</RouterLink>

          <div v-if="userMenuOpen" class="user-menu" role="menu">
            <button type="button" @click="goToProfile">个人中心</button>
            <button v-if="userStore.isAdmin" type="button" @click="goToAdmin">管理后台</button>
            <button type="button" @click="openChangePassword">修改密码</button>
            <button type="button" @click="handleLogout">退出登录</button>
          </div>
        </div>

        <button class="icon-button ghost mobile-menu-button" type="button" @click="toggleMobileMenu">
          ☰
        </button>
      </div>
    </header>

    <main class="content-shell">
      <RouterView />
    </main>

    <ChangePasswordDialog
      :open="passwordDialogOpen"
      @close="passwordDialogOpen = false"
    />
  </div>
</template>

/**
 * 前台默认布局：顶栏导航 + 侧边栏 + 主内容区
 */
<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useThemeStore } from '../stores/theme'
import ChangePasswordDialog from '../components/common/ChangePasswordDialog.vue'
import NotificationDropdown from '../components/notification/NotificationDropdown.vue'

const userStore = useUserStore()
const themeStore = useThemeStore()
const router = useRouter()
const searchQuery = ref('')
const userMenuOpen = ref(false)
const passwordDialogOpen = ref(false)
const mobileMenuOpen = ref(false)
const topbarActionsRef = ref(null)

/** 退出登录并跳转到登录页 */
function handleLogout() {
  userStore.logout()
  userMenuOpen.value = false
  router.push({ name: 'login' })
}

/** 提交搜索查询 */
function onSearch() {
  const q = String(searchQuery.value || '').trim()
  if (!q) {
    return
  }
  router.push({ name: 'search', query: { q } })
  mobileMenuOpen.value = false
}

/** 切换用户菜单的展开/收起 */
function toggleUserMenu() {
  userMenuOpen.value = !userMenuOpen.value
}

/** 跳转到个人主页 */
function goToProfile() {
  userMenuOpen.value = false
  router.push({ name: 'profile' })
}

function goToAdmin() {
  userMenuOpen.value = false
  mobileMenuOpen.value = false
  const target = userStore.isSuperAdmin ? 'admin-dashboard' : 'admin-posts'
  router.push({ name: target })
}

function openChangePassword() {
  passwordDialogOpen.value = true
  userMenuOpen.value = false
}

function toggleMobileMenu() {
  mobileMenuOpen.value = !mobileMenuOpen.value
}

function closeUserMenuOnOutsideClick(event) {
  if (!userMenuOpen.value) return
  if (topbarActionsRef.value?.contains(event.target)) return
  userMenuOpen.value = false
}

function closeUserMenuOnEscape(event) {
  if (event.key === 'Escape') {
    userMenuOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener('pointerdown', closeUserMenuOnOutsideClick)
  window.addEventListener('keydown', closeUserMenuOnEscape)
})

onBeforeUnmount(() => {
  window.removeEventListener('pointerdown', closeUserMenuOnOutsideClick)
  window.removeEventListener('keydown', closeUserMenuOnEscape)
})
</script>
