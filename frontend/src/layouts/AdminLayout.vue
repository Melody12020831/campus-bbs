<template>
  <div class="admin-shell">
    <aside class="admin-sidebar" :class="{ 'is-open': sidebarOpen }">
      <div class="sidebar-header">
        <RouterLink class="sidebar-brand" :to="navItems[0]?.path || '/admin/posts'">
          <span class="brand-mark">CB</span>
          <span class="brand-label">管理后台</span>
        </RouterLink>
        <button class="sidebar-close" type="button" @click="sidebarOpen = false">×</button>
      </div>

      <nav class="sidebar-nav">
        <RouterLink
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ 'is-active': isActive(item.path) }"
          @click="sidebarOpen = false"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label">{{ item.label }}</span>
        </RouterLink>
      </nav>

      <div class="sidebar-footer">
        <RouterLink class="nav-item home-link" to="/" @click="sidebarOpen = false">
          <span class="nav-icon">←</span>
          <span class="nav-label">返回前台</span>
        </RouterLink>
      </div>
    </aside>

    <div v-if="sidebarOpen" class="sidebar-backdrop" @click="sidebarOpen = false" />

    <div class="admin-main">
      <header class="admin-topbar">
        <button class="menu-toggle" type="button" @click="sidebarOpen = true">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12h18M3 6h18M3 18h18"/></svg>
        </button>
        <div class="topbar-breadcrumb">
          <RouterLink to="/">首页</RouterLink>
          <span class="breadcrumb-sep">/</span>
          <span class="current-route">{{ currentRouteLabel }}</span>
        </div>
        <div class="topbar-spacer" />
        <div class="topbar-user">
          <button
            type="button"
            class="icon-button ghost theme-toggle-admin"
            :aria-label="themeStore.theme === 'dark' ? '切换到白色主题' : '切换到黑色主题'"
            :title="themeStore.theme === 'dark' ? '切换到白色主题' : '切换到黑色主题'"
            @click="themeStore.toggle()"
          >{{ themeStore.theme === 'dark' ? '☀' : '🌙' }}</button>
          <span class="user-badge">{{ userStore.displayName }}</span>
          <button class="logout-btn" type="button" @click="handleLogout">退出</button>
        </div>
      </header>

      <main class="admin-content">
        <RouterView />
      </main>
    </div>
  </div>
</template>

/**
 * 管理后台布局：侧边栏导航 + 顶部操作栏 + 内容区
 */
<script setup>
import { computed, ref } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useThemeStore } from '../stores/theme'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const themeStore = useThemeStore()

const sidebarOpen = ref(false)

const navItems = computed(() => {
  if (!userStore.isSuperAdmin) {
    return [
      { path: '/admin/posts', icon: '\uD83D\uDCC4', label: '帖子管理' },
      { path: '/admin/comments', icon: '\uD83D\uDCAC', label: '评论管理' },
      { path: '/admin/boards', icon: '\uD83D\uDCCB', label: '板块管理' },
      { path: '/admin/reports', icon: '\uD83D\uDEA9', label: '举报管理' },
    ]
  }
  return [
    { path: '/admin/dashboard', icon: '\uD83D\uDCCA', label: '数据总览' },
    { path: '/admin/users', icon: '\uD83D\uDC64', label: '用户管理' },
    { path: '/admin/posts', icon: '\uD83D\uDCC4', label: '帖子管理' },
    { path: '/admin/comments', icon: '\uD83D\uDCAC', label: '评论管理' },
    { path: '/admin/boards', icon: '\uD83D\uDCCB', label: '板块管理' },
    { path: '/admin/reports', icon: '\uD83D\uDEA9', label: '举报管理' },
    { path: '/admin/audit-logs', icon: '\uD83D\uDCDD', label: '审计日志' },
  ]
})

const routeLabels = {
  '/admin/dashboard': '数据总览',
  '/admin/users': '用户管理',
  '/admin/posts': '帖子管理',
  '/admin/comments': '评论管理',
  '/admin/boards': '板块管理',
  '/admin/reports': '举报管理',
  '/admin/audit-logs': '审计日志',
}

const currentRouteLabel = computed(() => {
  const path = route.path
  for (const [prefix, label] of Object.entries(routeLabels)) {
    if (path.startsWith(prefix)) return label
  }
  return '管理后台'
})

function isActive(path) {
  return route.path.startsWith(path)
}

function handleLogout() {
  userStore.logout()
  router.push({ name: 'login' })
}
</script>

<style>
.admin-page {
  display: grid;
  gap: 18px;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.page-header h2 {
  margin: 0;
  font-size: 1.4rem;
  font-weight: 700;
}

.page-placeholder {
  color: var(--text-secondary);
  padding: 40px 20px;
  text-align: center;
  border: 2px dashed var(--border);
  border-radius: 12px;
  background: var(--surface-card);
}

.table-wrap {
  padding: 0;
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}

.data-table th {
  font-family: var(--font-mono);
  font-weight: 400;
  color: var(--text-secondary);
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 1.6px;
}

.data-table tbody tr:hover {
  background: color-mix(in srgb, var(--color-accent), transparent 97%);
}

.text-muted {
  color: var(--text-secondary);
}

.inline-error {
  padding: 10px 14px;
  border-radius: var(--radius-md);
  background: rgba(220, 38, 38, 0.06);
  border: 1px solid rgba(220, 38, 38, 0.2);
  color: var(--danger);
  font-size: 0.9rem;
}

.loading-text {
  color: var(--text-secondary);
  padding: 20px;
  text-align: center;
}

.action-link {
  border: 0;
  background: transparent;
  color: var(--color-link);
  font-size: 0.82rem;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
  cursor: pointer;
  padding: 4px 6px;
  border-radius: var(--radius-full);
  transition: background 0.15s ease;
}

.action-link:hover {
  background: var(--color-accent-light);
}

.action-link.danger {
  color: var(--danger);
}

.action-link.danger:hover {
  background: rgba(220, 38, 38, 0.08);
}

.search-bar {
  display: flex;
  gap: 10px;
}

.search-bar input {
  flex: 1;
  max-width: 360px;
}

.tag-anon {
  display: inline-block;
  padding: 1px 8px;
  border-radius: var(--radius-full);
  font-size: 0.7rem;
  font-weight: 600;
  background: rgba(107, 114, 128, 0.1);
  color: var(--text-secondary);
  vertical-align: middle;
}
</style>

<style scoped>
.admin-shell {
  display: flex;
  min-height: 100vh;
  background: var(--color-bg);
}

.admin-sidebar {
  width: 220px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: var(--surface-card);
  border-right: 1px solid var(--border);
  position: sticky;
  top: 0;
  height: 100vh;
  overflow-y: auto;
  z-index: 30;
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 14px;
  border-bottom: 1px solid var(--border);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  color: var(--text-primary);
}

.sidebar-brand .brand-mark {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 0.8rem;
  color: #FFFFFF;
  background: var(--accent);
}

.sidebar-brand .brand-label {
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1.6px;
  font-size: 0.95rem;
  text-transform: uppercase;
}

.sidebar-close {
  display: none;
  border: 0;
  background: transparent;
  color: var(--text-secondary);
  font-size: 1.3rem;
  cursor: pointer;
  padding: 4px;
}

.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 12px 10px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius-md);
  color: var(--text-primary);
  text-decoration: none;
  font-size: 0.9rem;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
  transition: all 0.15s ease;
}

.nav-item:hover {
  background: var(--color-accent-light);
  color: var(--accent);
}

.nav-item.is-active {
  background: var(--color-accent-light);
  color: var(--accent);
}

.nav-icon {
  width: 22px;
  text-align: center;
  font-size: 1rem;
}

.nav-label {
  line-height: 1.2;
}

.sidebar-footer {
  padding: 10px;
  border-top: 1px solid var(--border);
}

.home-link {
  color: var(--text-secondary);
  font-size: 0.85rem;
}

.home-link:hover {
  color: var(--accent);
}

.sidebar-backdrop {
  display: none;
}

.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.admin-topbar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 24px;
  background: var(--color-bg);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 20;
}

.menu-toggle {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: 0;
  background: transparent;
  cursor: pointer;
  color: var(--text-primary);
  border-radius: var(--radius-full);
  transition: background 0.15s ease;
}

.menu-toggle:hover {
  background: var(--color-accent-light);
}

.topbar-breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.9rem;
  font-family: var(--font-mono);
  letter-spacing: 1px;
  color: var(--text-secondary);
}

.topbar-breadcrumb a {
  color: var(--color-link);
  text-decoration: none;
}

.topbar-breadcrumb a:hover {
  text-decoration: underline;
}

.breadcrumb-sep {
  color: var(--border-strong);
}

.current-route {
  color: var(--text-primary);
  font-weight: 400;
}

.topbar-spacer {
  flex: 1;
}

.topbar-user {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.9rem;
}

.theme-toggle-admin {
  width: 34px;
  min-height: 34px;
  font-size: 1rem;
  color: var(--text-secondary);
}

.user-badge {
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
  color: var(--text-primary);
}

.logout-btn {
  border: 0;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  padding: 6px 10px;
  border-radius: var(--radius-full);
  font-size: 0.85rem;
  font-family: var(--font-mono);
  letter-spacing: 1px;
  transition: all 0.15s ease;
}

.logout-btn:hover {
  background: var(--color-accent-light);
  color: var(--accent);
}

.admin-content {
  flex: 1;
  padding: 24px;
}

@media (max-width: 820px) {
  .admin-sidebar {
    position: fixed;
    left: -240px;
    transition: left 0.25s ease;
  }

  .admin-sidebar.is-open {
    left: 0;
  }

  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.3);
    z-index: 29;
  }

  .sidebar-close {
    display: inline-flex;
  }

  .menu-toggle {
    display: inline-flex;
  }

  .admin-topbar {
    padding: 12px 16px;
  }

  .admin-content {
    padding: 16px;
  }
}
</style>
