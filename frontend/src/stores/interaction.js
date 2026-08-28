import { defineStore } from 'pinia'

import {
  addFavorite,
  fetchFavorites,
  fetchNotifications,
  markAllNotificationsRead,
  markNotificationRead,
  removeFavorite,
  toggleFollow,
  toggleLike,
} from '../api/interaction'
import { useAppStore } from './app'

// 通知轮询间隔（毫秒）
const POLL_INTERVAL_MS = 30000
// 用于避免并发重复请求的去重 Map
const pendingRequests = new Map()

/** 根据 targetType 和 targetId 生成唯一的缓存键 */
function buildTargetKey(targetType, targetId) {
  return `${targetType}:${targetId}`
}

/** 将后端分页响应规范化为统一格式，兼容数组和对象两种返回形态 */
function normalizePage(payload) {
  if (Array.isArray(payload)) {
    return {
      count: payload.length,
      next: null,
      previous: null,
      results: payload,
      unreadCount: 0,
    }
  }

  return {
    count: payload?.count || 0,
    next: payload?.next || null,
    previous: payload?.previous || null,
    results: payload?.results || [],
    unreadCount: payload?.unread_count || 0,
  }
}

/**
 * 同一 key 的异步任务只执行一次，后续调用复用之前返回的 Promise。
 * 用于避免并发点赞/收藏等请求重复发送。
 */
function runOnce(key, task) {
  if (pendingRequests.has(key)) {
    return pendingRequests.get(key)
  }

  const request = task().finally(() => {
    pendingRequests.delete(key)
  })
  pendingRequests.set(key, request)
  return request
}

// 用户交互状态管理：通知、点赞、收藏、关注
export const useInteractionStore = defineStore('interaction', {
  state: () => ({
    notifications: [],
    previewNotifications: [],
    unreadCount: 0,
    notificationCount: 0,
    nextPage: null,
    previousPage: null,
    currentPage: 1,
    notificationType: 'all',
    readFilter: 'all',
    loadingNotifications: false,
    pollingTimer: null,
    likedMap: {},
    favoriteMap: {},
    followMap: {},
    animatingTargets: {},
    favoritesLoaded: false,
  }),
  getters: {
    /** 是否有未读通知 */
    hasUnread: (state) => state.unreadCount > 0,
    /** 未读数超过 99 时显示 "99+" */
    cappedUnreadCount: (state) => (state.unreadCount > 99 ? '99+' : String(state.unreadCount)),
  },
  actions: {
    /** 根据当前筛选条件构造通知列表请求参数 */
    buildNotificationParams(page = 1) {
      const params = {
        page,
      }
      if (this.notificationType !== 'all') {
        params.type = this.notificationType
      }
      if (this.readFilter !== 'all') {
        params.is_read = this.readFilter === 'unread' ? 'false' : 'true'
      }
      return params
    },
    /** 加载通知列表，支持追加模式和分页 */
    async loadNotifications({ page = 1, append = false } = {}) {
      this.loadingNotifications = true
      try {
        const payload = await fetchNotifications(this.buildNotificationParams(page))
        const pageData = normalizePage(payload)
        this.notifications = append
          ? [...this.notifications, ...pageData.results]
          : pageData.results
        this.notificationCount = pageData.count
        this.nextPage = pageData.next
        this.previousPage = pageData.previous
        this.unreadCount = pageData.unreadCount
        this.currentPage = page
        return pageData
      } finally {
        this.loadingNotifications = false
      }
    },
    /** 加载最近的未读通知预览（用于顶部下拉菜单） */
    async loadUnreadPreview() {
      const payload = await fetchNotifications({
        is_read: 'false',
        page_size: 5,
      })
      const pageData = normalizePage(payload)
      this.previewNotifications = pageData.results
      this.unreadCount = pageData.unreadCount || pageData.count
      return pageData
    },
    /** 切换通知类型筛选并重新加载 */
    async setNotificationType(type) {
      this.notificationType = type
      return this.loadNotifications({ page: 1 })
    },
    /** 切换已读/未读筛选并重新加载 */
    async setReadFilter(filter) {
      this.readFilter = filter
      return this.loadNotifications({ page: 1 })
    },
    /** 将单条通知标记为已读 */
    async markRead(notificationId) {
      const wasUnread = this.notifications.some((item) => item.id === notificationId && !item.is_read) ||
        this.previewNotifications.some((item) => item.id === notificationId && !item.is_read)

      await markNotificationRead(notificationId)
      this.notifications = this.notifications.map((item) => (
        item.id === notificationId ? { ...item, is_read: true } : item
      ))
      this.previewNotifications = this.previewNotifications.filter((item) => item.id !== notificationId)
      if (wasUnread) {
        this.unreadCount = Math.max(0, this.unreadCount - 1)
      }
    },
    /** 批量将多条通知标记为已读，返回实际标记的数量 */
    async markManyRead(notificationIds) {
      const uniqueIds = [...new Set(notificationIds)]
      const unreadIds = uniqueIds.filter((notificationId) => (
        this.notifications.some((item) => item.id === notificationId && !item.is_read) ||
        this.previewNotifications.some((item) => item.id === notificationId && !item.is_read)
      ))

      await Promise.all(unreadIds.map((notificationId) => markNotificationRead(notificationId)))
      this.notifications = this.notifications.map((item) => (
        unreadIds.includes(item.id) ? { ...item, is_read: true } : item
      ))
      this.previewNotifications = this.previewNotifications.filter((item) => !unreadIds.includes(item.id))
      this.unreadCount = Math.max(0, this.unreadCount - unreadIds.length)
      return unreadIds.length
    },
    /** 将所有通知标记为已读 */
    async markAllRead() {
      await markAllNotificationsRead()
      this.notifications = this.notifications.map((item) => ({ ...item, is_read: true }))
      this.previewNotifications = []
      this.unreadCount = 0
    },
    /** 启动定时轮询未读通知（30 秒一次） */
    startNotificationPolling() {
      if (this.pollingTimer) {
        return
      }
      void this.loadUnreadPreview()
      this.pollingTimer = window.setInterval(() => {
        void this.loadUnreadPreview()
      }, POLL_INTERVAL_MS)
    },
    /** 停止通知轮询 */
    stopNotificationPolling() {
      if (!this.pollingTimer) {
        return
      }
      window.clearInterval(this.pollingTimer)
      this.pollingTimer = null
    },
    /** 点赞/取消点赞（带防并发和动画） */
    async toggleLikeStatus(targetType, targetId) {
      const key = buildTargetKey(targetType, targetId)
      const appStore = useAppStore()
      const result = await runOnce(`like:${key}`, () => toggleLike(targetType, targetId))
      this.likedMap[key] = {
        liked: Boolean(result?.liked),
        likeCount: result?.like_count || 0,
      }
      this.triggerTargetAnimation(`like:${key}`)
      appStore.pushToast(result?.liked ? '已点赞' : '已取消点赞', 'success')
      return this.likedMap[key]
    },
    /** 加载当前用户的收藏状态（惰加载，force 可强制刷新） */
    async loadFavoriteStatus({ force = false } = {}) {
      if (this.favoritesLoaded && !force) {
        return this.favoriteMap
      }

      const payload = await runOnce('favorite:list', () => fetchFavorites({ page_size: 100 }))
      const pageData = normalizePage(payload)
      const nextMap = {}
      pageData.results.forEach((favorite) => {
        nextMap[favorite.post] = {
          favorited: true,
          favoriteId: favorite.id,
        }
      })
      this.favoriteMap = nextMap
      this.favoritesLoaded = true
      return nextMap
    },
    /** 收藏帖子（已收藏时直接返回缓存） */
    async addFavoriteStatus(postId) {
      if (this.favoriteMap[postId]?.favorited) {
        return this.favoriteMap[postId]
      }

      const appStore = useAppStore()
      const favorite = await runOnce(`favorite:add:${postId}`, () => addFavorite(postId))
      this.favoriteMap[postId] = {
        favorited: true,
        favoriteId: favorite?.id,
      }
      this.triggerTargetAnimation(`favorite:${postId}`)
      appStore.pushToast('已收藏', 'success')
      return this.favoriteMap[postId]
    },
    /** 取消收藏帖子 */
    async removeFavoriteStatus(postId) {
      const favoriteId = this.favoriteMap[postId]?.favoriteId
      if (!favoriteId) {
        return null
      }

      const appStore = useAppStore()
      await runOnce(`favorite:remove:${favoriteId}`, () => removeFavorite(favoriteId))
      this.favoriteMap[postId] = {
        favorited: false,
        favoriteId: null,
      }
      appStore.pushToast('已取消收藏', 'info')
      return this.favoriteMap[postId]
    },
    /** 关注/取消关注用户 */
    async toggleFollowStatus(userId) {
      const appStore = useAppStore()
      const result = await runOnce(`follow:${userId}`, () => toggleFollow(userId))
      this.followMap[userId] = Boolean(result?.followed)
      this.triggerTargetAnimation(`follow:${userId}`)
      appStore.pushToast(result?.followed ? '已关注' : '已取消关注', 'success')
      return this.followMap[userId]
    },
    /** 触发目标元素的 CSS 动画（360ms 后自动复位） */
    triggerTargetAnimation(key) {
      this.animatingTargets[key] = true
      window.setTimeout(() => {
        this.animatingTargets[key] = false
      }, 360)
    },
    /** 检查某个目标是否正在播放动画 */
    isAnimating(key) {
      return Boolean(this.animatingTargets[key])
    },
  },
})
