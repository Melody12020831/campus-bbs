import { defineStore } from 'pinia'
import client from '../api/client'

// 管理后台全局状态，涵盖统计、用户、帖子、评论、版块、举报、审计日志和排行榜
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
    /** 获取后台首页的概览统计数据 */
    async fetchStatsOverview() {
      const data = await client.get('/admin/stats/overview/')
      this.statsOverview = data
      return data
    },
    /** 获取近 N 天的每日统计趋势 */
    async fetchDailyStats(days = 7) {
      const data = await client.get(`/admin/stats/daily/?days=${days}`)
      this.dailyStats = data
      return data
    },
    /** 获取近期活跃用户列表 */
    async fetchActiveUsers() {
      const data = await client.get('/admin/stats/active-users/')
      this.activeUsers = data
      return data
    },
    /** 分页搜索用户，支持关键字搜索 */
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
    /** 修改指定用户的角色 */
    async changeUserRole(userId, role) {
      return client.patch(`/admin/users/${userId}/role/`, { role })
    },
    /** 封禁用户，需提供原因和过期时间 */
    async banUser(userId, { reason, expires_at: expiresAt }) {
      return client.post(`/admin/users/${userId}/ban/`, { reason, expires_at: expiresAt })
    },
    /** 解封用户 */
    async unbanUser(recordId) {
      return client.patch(`/admin/ban-records/${recordId}/unban/`)
    },
    /** 查询用户的封禁历史 */
    async fetchBanHistory(userId) {
      return client.get(`/admin/users/${userId}/ban-history/`)
    },
    /** 分页获取全站帖子，支持搜索和版块筛选 */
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
    /** 管理员删除帖子 */
    async deletePost(postId) {
      return client.delete(`/admin/posts/${postId}/`)
    },
    /** 置顶/取消置顶帖子 */
    async togglePin(postId, isPinned) {
      return client.patch(`/admin/posts/${postId}/pin/`, { is_pinned: isPinned })
    },
    /** 加精/取消加精帖子 */
    async toggleFeature(postId, isFeatured) {
      return client.patch(`/admin/posts/${postId}/feature/`, { is_featured: isFeatured })
    },
    /** 分页获取全站评论，支持搜索/作者/帖子筛选 */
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
    /** 管理员删除评论 */
    async deleteComment(commentId) {
      return client.delete(`/admin/comments/${commentId}/`)
    },
    /** 获取所有版块列表 */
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
    /** 更新版块信息 */
    async updateBoard(slug, payload) {
      return client.put(`/admin/boards/${slug}/`, payload)
    },
    /** 为版块指派版主 */
    async assignModerator(slug, moderatorId) {
      return client.patch(`/admin/boards/${slug}/moderator/`, { moderator_id: moderatorId })
    },
    /** 移除版块版主 */
    async removeModerator(slug) {
      return client.patch(`/admin/boards/${slug}/moderator/`, { moderator_id: null })
    },
    /** 分页获取举报列表，支持状态筛选 */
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
    /** 处理举报：通过或驳回 */
    async handleReport(reportId, payload) {
      const body = typeof payload === 'string' ? { status: payload } : payload
      return client.patch(`/admin/reports/${reportId}/`, body)
    },
    /** 分页获取操作审计日志，支持动作/操作人/目标类型筛选 */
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
    /** 获取指定周期的声望排行榜 */
    async fetchLeaderboard(period = 'all', limit = 50) {
      const data = await client.get(`/reputation/leaderboard/?period=${period}&limit=${limit}`)
      this.leaderboard = data
      this.leaderboardPeriod = period
      return data
    },
    /** 获取当前管理员的声望等级（容错，失败返回 null） */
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
    /** 获取当前管理员的声望变动记录（容错，失败返回 null） */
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
