import { defineStore } from 'pinia'

import client, {
  clearStoredTokens,
  getStoredAccessToken,
  getStoredRefreshToken,
  setStoredTokens,
} from '../api/client'

// 模块级变量：确保并发调用 bootstrap() 时共享同一个 Promise，而不是提前返回 null
let _bootstrapPromise = null

// 用户认证与个人信息状态管理
export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    accessToken: '',
    refreshToken: '',
    bootstrapped: false,
    bootstrapping: false,
  }),
  getters: {
    /** 判断用户是否已登录（同时存在 accessToken 和 user 信息） */
    isLoggedIn: (state) => Boolean(state.accessToken && state.user),
    /** 判断用户是否为管理员或版主 */
    isAdmin: (state) => state.user?.role === 'admin' || state.user?.role === 'moderator',
    /** 判断用户是否为超级管理员 */
    isSuperAdmin: (state) => state.user?.role === 'admin',
    /** 优先返回昵称，其次用户名/学号，最后为默认值 */
    displayName: (state) => state.user?.nickname || state.user?.username || state.user?.student_id || 'Campus User',
    /** 取用户名的前两个字符作为头像占位标签 */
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
    /** 将登录响应中的 tokens 和 user 写入 store 并持久化 */
    applySession({ access, refresh, user }) {
      this.accessToken = access || ''
      this.refreshToken = refresh || ''
      this.user = user || null
      setStoredTokens({ access: this.accessToken, refresh: this.refreshToken })
    },
    /** 从 localStorage 恢复 tokens */
    hydrateFromStorage() {
      this.accessToken = getStoredAccessToken() || ''
      this.refreshToken = getStoredRefreshToken() || ''
    },
    /** 清除所有登录状态并重置 bootstrap */
    clearSession() {
      this.user = null
      this.accessToken = ''
      this.refreshToken = ''
      this.bootstrapped = true
      _bootstrapPromise = null
      clearStoredTokens()
    },
    /**
     * 应用启动时初始化认证状态。
     * 若有本地 token 则自动获取用户信息，并发调用时共享同一个 Promise。
     */
    async bootstrap() {
      if (this.bootstrapped) {
        return this.user
      }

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
    /** 登录：提交凭证 → 获取 tokens → 获取用户信息 */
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
    /** 注册用户，注册成功后自动登录 */
    async register(payload) {
      await client.post('/auth/register/', payload)

      return this.login({
        username: payload.username,
        password: payload.password,
      })
    },
    /** 手动刷新当前用户信息 */
    async fetchProfile() {
      const profile = await client.get('/auth/me/')
      this.user = profile
      return profile
    },
    /** 获取指定用户的公开资料（容错，失败返回 null） */
    async fetchUserProfile(id) {
      try {
        const profile = await client.get(`/auth/${id}/`)
        return profile
      } catch {
        return null
      }
    },
    /** 获取指定用户的帖子列表 */
    async fetchUserPosts(id) {
      const data = await client.get(`/auth/${id}/posts/`)
      return data
    },
    /** 更新当前用户的个人资料 */
    async updateProfile(payload) {
      const profile = await client.put('/auth/me/', payload)
      this.user = profile
      return profile
    },
    /** 修改当前用户的密码 */
    async changePassword(payload) {
      return client.post('/auth/change-password/', payload)
    },
    /** 登出：清除所有认证状态 */
    logout() {
      this.clearSession()
    },
  },
})
