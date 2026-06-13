import { defineStore } from 'pinia'
import client from '../api/client'

export const useAdminStore = defineStore('admin', {
  state: () => ({
    statsOverview: null,
    dailyStats: [],
    activeUsers: null,
    users: [],
    usersCount: 0,
    usersLoading: false,
    posts: [],
    postsLoading: false,
    comments: [],
    commentsLoading: false,
    boards: [],
    boardsLoading: false,
    reports: [],
    reportsLoading: false,
    auditLogs: [],
    auditLogsLoading: false,
    leaderboard: [],
    leaderboardPeriod: 'all',
    myLevel: null,
    myPoints: null,
  }),
  actions: {
    async fetchStatsOverview() {
      const data = await client.get('/admin/stats/overview/')
      this.statsOverview = data
      return data
    },
    async fetchDailyStats(days = 7) {
      const data = await client.get(`/admin/stats/daily/?days=${days}`)
      this.dailyStats = data
      return data
    },
    async fetchActiveUsers() {
      const data = await client.get('/admin/stats/active-users/')
      this.activeUsers = data
      return data
    },
    async fetchUsers({ page = 1, search = '' } = {}) {
      this.usersLoading = true
      try {
        const params = { page }
        if (search) params.search = search
        const data = await client.get('/admin/users/', { params })
        this.users = data.results
        this.usersCount = data.count
        return data
      } finally {
        this.usersLoading = false
      }
    },
    async changeUserRole(userId, role) {
      return client.patch(`/admin/users/${userId}/role/`, { role })
    },
    async banUser(userId, { reason, expires_at: expiresAt }) {
      return client.post(`/admin/users/${userId}/ban/`, { reason, expires_at: expiresAt })
    },
    async unbanUser(recordId) {
      return client.patch(`/admin/ban-records/${recordId}/unban/`)
    },
    async fetchBanHistory(userId) {
      return client.get(`/admin/users/${userId}/ban-history/`)
    },
    async fetchPosts({ page = 1, search = '', board = '' } = {}) {
      this.postsLoading = true
      try {
        const params = { page }
        if (search) params.search = search
        if (board) params.board = board
        const data = await client.get('/admin/posts/', { params })
        this.posts = data
        return data
      } finally {
        this.postsLoading = false
      }
    },
    async deletePost(postId) {
      return client.delete(`/admin/posts/${postId}/`)
    },
    async togglePin(postId, isPinned) {
      return client.patch(`/admin/posts/${postId}/pin/`, { is_pinned: isPinned })
    },
    async toggleFeature(postId, isFeatured) {
      return client.patch(`/admin/posts/${postId}/feature/`, { is_featured: isFeatured })
    },
    async fetchComments({ page = 1, search = '', author = '', post = '' } = {}) {
      this.commentsLoading = true
      try {
        const params = { page }
        if (search) params.search = search
        if (author) params.author = author
        if (post) params.post = post
        const data = await client.get('/admin/comments/', { params })
        this.comments = data
        return data
      } finally {
        this.commentsLoading = false
      }
    },
    async deleteComment(commentId) {
      return client.delete(`/admin/comments/${commentId}/`)
    },
    async fetchBoards() {
      this.boardsLoading = true
      try {
        const data = await client.get('/admin/boards/')
        this.boards = data
        return data
      } finally {
        this.boardsLoading = false
      }
    },
    async updateBoard(slug, payload) {
      return client.put(`/admin/boards/${slug}/`, payload)
    },
    async assignModerator(slug, moderatorId) {
      return client.patch(`/admin/boards/${slug}/moderator/`, { moderator_id: moderatorId })
    },
    async removeModerator(slug) {
      return client.patch(`/admin/boards/${slug}/moderator/`, { moderator_id: null })
    },
    async fetchReports({ status = '' } = {}) {
      this.reportsLoading = true
      try {
        const params = {}
        if (status) params.status = status
        const data = await client.get('/admin/reports/', { params })
        this.reports = data
        return data
      } finally {
        this.reportsLoading = false
      }
    },
    async handleReport(reportId, payload) {
      const body = typeof payload === 'string' ? { status: payload } : payload
      return client.patch(`/admin/reports/${reportId}/`, body)
    },
    async fetchAuditLogs({ action = '', operator = '', targetType = '' } = {}) {
      this.auditLogsLoading = true
      try {
        const params = {}
        if (action) params.action = action
        if (operator) params.operator = operator
        if (targetType) params.target_type = targetType
        const data = await client.get('/admin/audit-logs/', { params })
        this.auditLogs = data
        return data
      } finally {
        this.auditLogsLoading = false
      }
    },
    async fetchLeaderboard(period = 'all', limit = 50) {
      const data = await client.get(`/reputation/leaderboard/?period=${period}&limit=${limit}`)
      this.leaderboard = data
      this.leaderboardPeriod = period
      return data
    },
    async fetchMyLevel() {
      try {
        const data = await client.get('/reputation/level/')
        this.myLevel = data
        return data
      } catch {
        this.myLevel = null
        return null
      }
    },
    async fetchMyPoints() {
      try {
        const data = await client.get('/reputation/history/')
        this.myPoints = data
        return data
      } catch {
        this.myPoints = null
        return null
      }
    },
  },
})
