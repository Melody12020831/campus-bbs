// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'

// Mock stores and API BEFORE importing router
const mockStore = vi.hoisted(() => {
  const store = {
    bootstrapped: false,
    isLoggedIn: false,
    isAdmin: false,
    clearSession: vi.fn(),
    bootstrap: vi.fn().mockResolvedValue(undefined),
  }
  return { store }
})

// Mock all lazy-loaded view imports
vi.mock('../layouts/DefaultLayout.vue', () => ({ default: { template: '<router-view />' } }))
vi.mock('../views/HomeView.vue', () => ({ default: { template: '<div>Home</div>' } }))
vi.mock('../views/auth/LoginView.vue', () => ({ default: { template: '<div>Login</div>' } }))
vi.mock('../views/auth/RegisterView.vue', () => ({ default: { template: '<div>Register</div>' } }))
vi.mock('../views/board/BoardView.vue', () => ({ default: { template: '<div>Board</div>' } }))
vi.mock('../views/board/BoardsView.vue', () => ({ default: { template: '<div>Boards</div>' } }))
vi.mock('../views/notification/NotificationView.vue', () => ({ default: { template: '<div>Notifications</div>' } }))
vi.mock('../views/post/PostCreateView.vue', () => ({ default: { template: '<div>Create</div>' } }))
vi.mock('../views/post/PostDetailView.vue', () => ({ default: { template: '<div>Detail</div>' } }))
vi.mock('../views/post/NewTopicsView.vue', () => ({ default: { template: '<div>NewTopics</div>' } }))
vi.mock('../views/profile/ProfileView.vue', () => ({ default: { template: '<div>Profile</div>' } }))
vi.mock('../views/profile/UserView.vue', () => ({ default: { template: '<div>User</div>' } }))
vi.mock('../views/search/SearchView.vue', () => ({ default: { template: '<div>Search</div>' } }))

vi.mock('./admin', () => ({
  default: {
    path: '/admin',
    component: { template: '<router-view />' },
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: 'dashboard',
        name: 'admin-dashboard',
        component: { template: '<div>Admin Dashboard</div>' },
        meta: { requiresAuth: true, requiresAdmin: true },
      },
    ],
  },
  leaderboardRoute: {
    path: 'leaderboard',
    name: 'leaderboard',
    component: { template: '<div>Leaderboard</div>' },
    meta: { requiresAuth: true },
  },
}))

vi.mock('../stores/user', () => ({
  useUserStore: vi.fn(() => mockStore.store),
}))

vi.mock('../stores/app', () => ({
  useAppStore: vi.fn(() => ({
    pushToast: vi.fn(),
  })),
}))

vi.mock('../api/client', () => ({
  setAuthFailureHandler: vi.fn(),
}))

function resetStore() {
  Object.assign(mockStore.store, {
    bootstrapped: false,
    isLoggedIn: false,
    isAdmin: false,
  })
  mockStore.store.clearSession.mockClear()
  mockStore.store.bootstrap.mockResolvedValue(undefined)
}

describe('router beforeEach guards', () => {
  beforeEach(() => {
    vi.resetModules()
    resetStore()
  })

  it('redirects to login when requiresAuth and not logged in', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = true
    mockStore.store.isLoggedIn = false
    await router.push('/')
    await router.isReady()
    expect(router.currentRoute.value.name).toBe('login')
  })

  it('redirects to login with redirect query param', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = true
    mockStore.store.isLoggedIn = false
    await router.push('/board/tech')
    await router.isReady()
    expect(router.currentRoute.value.name).toBe('login')
    expect(router.currentRoute.value.query.redirect).toBe('/board/tech')
  })

  it('allows access when requiresAuth and logged in', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = true
    mockStore.store.isLoggedIn = true
    await router.push('/')
    await router.isReady()
    expect(router.currentRoute.value.name).toBe('home')
  })

  it('redirects to home when guestOnly and logged in', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = true
    mockStore.store.isLoggedIn = true
    await router.push('/login')
    await router.isReady()
    expect(router.currentRoute.value.name).toBe('home')
  })

  it('allows access to guestOnly when not logged in', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = true
    mockStore.store.isLoggedIn = false
    await router.push('/login')
    await router.isReady()
    expect(router.currentRoute.value.name).toBe('login')
  })

  it('redirects to home when requiresAdmin and not admin', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = true
    mockStore.store.isLoggedIn = true
    mockStore.store.isAdmin = false
    await router.push('/admin/dashboard')
    await router.isReady()
    expect(router.currentRoute.value.name).toBe('home')
  })

  it('allows access when requiresAdmin and is admin', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = true
    mockStore.store.isLoggedIn = true
    mockStore.store.isAdmin = true
    await router.push('/admin/dashboard')
    await router.isReady()
    expect(router.currentRoute.value.name).toBe('admin-dashboard')
  })

  it('bootstraps user store when not bootstrapped', async () => {
    const { default: router } = await import('./index')
    mockStore.store.bootstrapped = false
    await router.push('/login')
    await router.isReady()
    expect(mockStore.store.bootstrap).toHaveBeenCalledOnce()
  })
})
