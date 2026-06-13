<template>
  <div class="layout-shell">
    <header class="topbar">
      <div class="topbar-left">
        <RouterLink class="brand-link" :to="{ name: 'home' }">
          <span class="brand-mark">📋</span>
          <span class="brand-copy"><strong>Campus BBS</strong></span>
        </RouterLink>

        <nav class="top-links" :class="{ 'is-open': mobileMenuOpen }">
          <RouterLink to="/boards" @click="mobileMenuOpen = false">版面列表</RouterLink>
          <RouterLink to="/new-topics" @click="mobileMenuOpen = false">新帖</RouterLink>
          <RouterLink to="/search" @click="mobileMenuOpen = false">搜索</RouterLink>
          <RouterLink to="/notifications" @click="mobileMenuOpen = false">通知</RouterLink>
          <RouterLink to="/leaderboard" @click="mobileMenuOpen = false">积分榜</RouterLink>
        </nav>
      </div>

      <div class="topbar-center">
        <form class="search-form" @submit.prevent="onSearch">
          <span class="search-icon">🔎</span>
          <input v-model="searchQuery" type="search" placeholder="搜索帖子、板块、用户" aria-label="搜索" />
          <button class="search-button" type="submit">搜索</button>
        </form>
      </div>

      <div class="topbar-right">
        <div class="topbar-actions">
          <NotificationDropdown />

          <button
            v-if="userStore.isLoggedIn"
            type="button"
            class="user-chip"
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

          <div v-if="userMenuOpen" class="user-menu">
            <button type="button" @click="goToProfile">个人中心</button>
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

<script setup>
import { ref } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import ChangePasswordDialog from '../components/common/ChangePasswordDialog.vue'
import NotificationDropdown from '../components/notification/NotificationDropdown.vue'

const userStore = useUserStore()
const router = useRouter()
const searchQuery = ref('')
const userMenuOpen = ref(false)
const passwordDialogOpen = ref(false)
const mobileMenuOpen = ref(false)

function handleLogout() {
  userStore.logout()
  userMenuOpen.value = false
  router.push({ name: 'login' })
}

function onSearch() {
  const q = String(searchQuery.value || '').trim()
  if (!q) {
    return
  }
  router.push({ name: 'search', query: { q } })
  mobileMenuOpen.value = false
}

function toggleUserMenu() {
  userMenuOpen.value = !userMenuOpen.value
}

function goToProfile() {
  userMenuOpen.value = false
  router.push({ name: 'profile' })
}

function openChangePassword() {
  passwordDialogOpen.value = true
  userMenuOpen.value = false
}

function toggleMobileMenu() {
  mobileMenuOpen.value = !mobileMenuOpen.value
}
</script>
