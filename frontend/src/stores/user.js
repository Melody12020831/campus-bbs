import { defineStore } from 'pinia'

import client, {
  clearStoredTokens,
  getStoredAccessToken,
  getStoredRefreshToken,
  setStoredTokens,
} from '../api/client'

// 模块级变量：确保并发调用 bootstrap() 时共享同一个 Promise，而不是提前返回 null
let _bootstrapPromise = null

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    accessToken: '',
    refreshToken: '',
    bootstrapped: false,
    bootstrapping: false,
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.accessToken && state.user),
    isAdmin: (state) => state.user?.role === 'admin' || state.user?.role === 'moderator',
    isSuperAdmin: (state) => state.user?.role === 'admin',
    displayName: (state) => state.user?.nickname || state.user?.username || state.user?.student_id || 'Campus User',
    avatarLabel: (state) => {
      const source = state.user?.nickname || state.user?.username || state.user?.student_id || 'CU'
      return source
        .split(/\s+/)
        .map((part) => part.charAt(0))
        .join('')
        .slice(0, 2)
        .toUpperCase()
    },
  },
  actions: {
    applySession({ access, refresh, user }) {
      this.accessToken = access || ''
      this.refreshToken = refresh || ''
      this.user = user || null
      setStoredTokens({ access: this.accessToken, refresh: this.refreshToken })
    },
    hydrateFromStorage() {
      this.accessToken = getStoredAccessToken() || ''
      this.refreshToken = getStoredRefreshToken() || ''
    },
    clearSession() {
      this.user = null
      this.accessToken = ''
      this.refreshToken = ''
      this.bootstrapped = true
      _bootstrapPromise = null
      clearStoredTokens()
    },
    async bootstrap() {
      if (this.bootstrapped) {
        return this.user
      }

      // 若已有正在进行的 bootstrap，返回同一个 Promise 而不是立即返回 null
      if (_bootstrapPromise) {
        return _bootstrapPromise
      }

      _bootstrapPromise = (async () => {
        this.bootstrapping = true
        this.hydrateFromStorage()

        try {
          if (!this.accessToken) {
            this.user = null
            return null
          }

          const profile = await client.get('/auth/me/')
          this.user = profile
          return profile
        } catch {
          this.clearSession()
          return null
        } finally {
          this.bootstrapping = false
          this.bootstrapped = true
          _bootstrapPromise = null
        }
      })()

      return _bootstrapPromise
    },
    async login({ username, password }) {
      const tokenPayload = await client.post('/auth/login/', {
        username: username,
        password,
      })

      this.applySession({
        access: tokenPayload.access,
        refresh: tokenPayload.refresh,
        user: null,
      })

      const profile = await client.get('/auth/me/')
      this.user = profile
      // 登录后标记为已 bootstrap，避免路由守卫再次发起 /auth/me/ 请求
      this.bootstrapped = true
      return profile
    },
    async register(payload) {
      await client.post('/auth/register/', payload)

      return this.login({
        username: payload.username,
        password: payload.password,
      })
    },
    async fetchProfile() {
      const profile = await client.get('/auth/me/')
      this.user = profile
      return profile
    },
    async fetchUserProfile(id) {
      try {
        const profile = await client.get(`/auth/${id}/`)
        return profile
      } catch {
        return null
      }
    },
    async fetchUserPosts(id) {
      const data = await client.get(`/auth/${id}/posts/`)
      return data
    },
    async updateProfile(payload) {
      const profile = await client.put('/auth/me/', payload)
      this.user = profile
      return profile
    },
    async changePassword(payload) {
      return client.post('/auth/change-password/', payload)
    },
    logout() {
      this.clearSession()
    },
  },
})
