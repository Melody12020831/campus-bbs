// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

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
import { useInteractionStore } from './interaction'

vi.mock('../api/interaction', () => ({
  addFavorite: vi.fn(),
  fetchFavorites: vi.fn(),
  fetchNotifications: vi.fn(),
  markAllNotificationsRead: vi.fn(),
  markNotificationRead: vi.fn(),
  removeFavorite: vi.fn(),
  toggleFollow: vi.fn(),
  toggleLike: vi.fn(),
}))

const NOTIFICATIONS_PAYLOAD = {
  count: 2,
  next: '/api/interactions/notifications/?page=2',
  previous: null,
  unread_count: 1,
  results: [
    {
      id: 1,
      type: 'like',
      is_read: false,
      post: 3,
      post_title: '测试帖子',
    },
    {
      id: 2,
      type: 'comment',
      is_read: true,
      post: 4,
      post_title: '另一篇帖子',
    },
  ],
}

beforeEach(() => {
  setActivePinia(createPinia())
  vi.useRealTimers()
  vi.clearAllMocks()
})

describe('interaction store notifications', () => {
  it('loads paginated notifications and unread count', async () => {
    fetchNotifications.mockResolvedValueOnce(NOTIFICATIONS_PAYLOAD)
    const store = useInteractionStore()

    const pageData = await store.loadNotifications({ page: 2 })

    expect(fetchNotifications).toHaveBeenCalledWith({ page: 2 })
    expect(pageData.count).toBe(2)
    expect(store.notifications).toHaveLength(2)
    expect(store.notificationCount).toBe(2)
    expect(store.unreadCount).toBe(1)
    expect(store.currentPage).toBe(2)
    expect(store.nextPage).toContain('page=2')
    expect(store.loadingNotifications).toBe(false)
  })

  it('appends notifications when loading more pages', async () => {
    fetchNotifications
      .mockResolvedValueOnce({ ...NOTIFICATIONS_PAYLOAD, results: [NOTIFICATIONS_PAYLOAD.results[0]] })
      .mockResolvedValueOnce({ ...NOTIFICATIONS_PAYLOAD, results: [NOTIFICATIONS_PAYLOAD.results[1]] })
    const store = useInteractionStore()

    await store.loadNotifications({ page: 1 })
    await store.loadNotifications({ page: 2, append: true })

    expect(store.notifications.map((item) => item.id)).toEqual([1, 2])
  })

  it('builds type and read filters for notification requests', async () => {
    fetchNotifications.mockResolvedValue(NOTIFICATIONS_PAYLOAD)
    const store = useInteractionStore()

    await store.setNotificationType('reply')
    await store.setReadFilter('unread')

    expect(fetchNotifications).toHaveBeenNthCalledWith(1, {
      page: 1,
      type: 'reply',
    })
    expect(fetchNotifications).toHaveBeenNthCalledWith(2, {
      page: 1,
      type: 'reply',
      is_read: 'false',
    })
  })

  it('loads unread preview for the topbar dropdown', async () => {
    fetchNotifications.mockResolvedValueOnce(NOTIFICATIONS_PAYLOAD)
    const store = useInteractionStore()

    await store.loadUnreadPreview()

    expect(fetchNotifications).toHaveBeenCalledWith({
      is_read: 'false',
      page_size: 5,
    })
    expect(store.previewNotifications).toHaveLength(2)
    expect(store.unreadCount).toBe(1)
  })

  it('marks one notification read and updates local state', async () => {
    markNotificationRead.mockResolvedValueOnce({})
    const store = useInteractionStore()
    store.notifications = NOTIFICATIONS_PAYLOAD.results
    store.previewNotifications = NOTIFICATIONS_PAYLOAD.results
    store.unreadCount = 1

    await store.markRead(1)

    expect(markNotificationRead).toHaveBeenCalledWith(1)
    expect(store.notifications[0].is_read).toBe(true)
    expect(store.previewNotifications.map((item) => item.id)).toEqual([2])
    expect(store.unreadCount).toBe(0)
  })

  it('marks selected unread notifications read without changing already-read count', async () => {
    markNotificationRead.mockResolvedValue({})
    const store = useInteractionStore()
    store.notifications = NOTIFICATIONS_PAYLOAD.results
    store.previewNotifications = NOTIFICATIONS_PAYLOAD.results
    store.unreadCount = 1

    const markedCount = await store.markManyRead([1, 2, 1])

    expect(markNotificationRead).toHaveBeenCalledTimes(1)
    expect(markNotificationRead).toHaveBeenCalledWith(1)
    expect(markedCount).toBe(1)
    expect(store.notifications.every((item) => item.is_read)).toBe(true)
    expect(store.previewNotifications.map((item) => item.id)).toEqual([2])
    expect(store.unreadCount).toBe(0)
  })

  it('marks all notifications read and clears preview', async () => {
    markAllNotificationsRead.mockResolvedValueOnce({})
    const store = useInteractionStore()
    store.notifications = NOTIFICATIONS_PAYLOAD.results
    store.previewNotifications = NOTIFICATIONS_PAYLOAD.results
    store.unreadCount = 2

    await store.markAllRead()

    expect(markAllNotificationsRead).toHaveBeenCalled()
    expect(store.notifications.every((item) => item.is_read)).toBe(true)
    expect(store.previewNotifications).toEqual([])
    expect(store.unreadCount).toBe(0)
  })

  it('starts and stops notification polling', async () => {
    vi.useFakeTimers()
    fetchNotifications.mockResolvedValue(NOTIFICATIONS_PAYLOAD)
    const store = useInteractionStore()

    store.startNotificationPolling()
    store.startNotificationPolling()

    expect(store.pollingTimer).not.toBeNull()
    expect(fetchNotifications).toHaveBeenCalledTimes(1)

    vi.advanceTimersByTime(30000)
    expect(fetchNotifications).toHaveBeenCalledTimes(2)

    store.stopNotificationPolling()
    expect(store.pollingTimer).toBeNull()
  })
})

describe('interaction store state cache', () => {
  it('caches like status and exposes animation state', async () => {
    vi.useFakeTimers()
    toggleLike.mockResolvedValueOnce({ liked: true, like_count: 7 })
    const store = useInteractionStore()

    const result = await store.toggleLikeStatus('post', 5)

    expect(toggleLike).toHaveBeenCalledWith('post', 5)
    expect(result).toEqual({ liked: true, likeCount: 7 })
    expect(store.likedMap['post:5']).toEqual({ liked: true, likeCount: 7 })
    expect(store.isAnimating('like:post:5')).toBe(true)

    vi.advanceTimersByTime(360)
    expect(store.isAnimating('like:post:5')).toBe(false)
  })

  it('deduplicates repeated like requests for the same target', async () => {
    let resolveRequest
    toggleLike.mockReturnValue(new Promise((resolve) => {
      resolveRequest = resolve
    }))
    const store = useInteractionStore()

    const firstRequest = store.toggleLikeStatus('post', 6)
    const secondRequest = store.toggleLikeStatus('post', 6)
    resolveRequest({ liked: true, like_count: 1 })

    await Promise.all([firstRequest, secondRequest])

    expect(toggleLike).toHaveBeenCalledTimes(1)
    expect(store.likedMap['post:6']).toEqual({ liked: true, likeCount: 1 })
  })

  it('loads favorite cache from favorite list', async () => {
    fetchFavorites.mockResolvedValueOnce({
      results: [
        { id: 10, post: 3 },
        { id: 11, post: 4 },
      ],
    })
    const store = useInteractionStore()

    await store.loadFavoriteStatus()

    expect(fetchFavorites).toHaveBeenCalledWith({ page_size: 100 })
    expect(store.favoriteMap).toEqual({
      3: { favorited: true, favoriteId: 10 },
      4: { favorited: true, favoriteId: 11 },
    })
  })

  it('reuses loaded favorite cache unless forced', async () => {
    fetchFavorites.mockResolvedValue({
      results: [
        { id: 10, post: 3 },
      ],
    })
    const store = useInteractionStore()

    await store.loadFavoriteStatus()
    await store.loadFavoriteStatus()
    await store.loadFavoriteStatus({ force: true })

    expect(fetchFavorites).toHaveBeenCalledTimes(2)
  })

  it('adds and removes favorite status', async () => {
    addFavorite.mockResolvedValueOnce({ id: 20 })
    removeFavorite.mockResolvedValueOnce({})
    const store = useInteractionStore()

    await store.addFavoriteStatus(9)
    expect(addFavorite).toHaveBeenCalledWith(9)
    expect(store.favoriteMap[9]).toEqual({ favorited: true, favoriteId: 20 })

    await store.removeFavoriteStatus(9)
    expect(removeFavorite).toHaveBeenCalledWith(20)
    expect(store.favoriteMap[9]).toEqual({ favorited: false, favoriteId: null })
  })

  it('does not create favorite again when post is already cached as favorited', async () => {
    const store = useInteractionStore()
    store.favoriteMap[12] = {
      favorited: true,
      favoriteId: 28,
    }

    const result = await store.addFavoriteStatus(12)

    expect(addFavorite).not.toHaveBeenCalled()
    expect(result).toEqual({ favorited: true, favoriteId: 28 })
  })

  it('returns null when removing a post without favorite id', async () => {
    const store = useInteractionStore()

    const result = await store.removeFavoriteStatus(404)

    expect(result).toBeNull()
    expect(removeFavorite).not.toHaveBeenCalled()
  })

  it('caches follow status and triggers animation state', async () => {
    vi.useFakeTimers()
    toggleFollow.mockResolvedValueOnce({ followed: true })
    const store = useInteractionStore()

    const followed = await store.toggleFollowStatus(88)

    expect(toggleFollow).toHaveBeenCalledWith(88)
    expect(followed).toBe(true)
    expect(store.followMap[88]).toBe(true)
    expect(store.isAnimating('follow:88')).toBe(true)

    vi.advanceTimersByTime(360)
    expect(store.isAnimating('follow:88')).toBe(false)
  })

  it('pushes toast messages for interaction feedback', async () => {
    toggleLike.mockResolvedValueOnce({ liked: true, like_count: 3 })
    addFavorite.mockResolvedValueOnce({ id: 30 })
    toggleFollow.mockResolvedValueOnce({ followed: true })
    const store = useInteractionStore()
    const appStore = useAppStore()

    await store.toggleLikeStatus('comment', 3)
    await store.addFavoriteStatus(4)
    await store.toggleFollowStatus(5)

    expect(appStore.toasts.map((toast) => toast.message)).toEqual(
      expect.arrayContaining(['已点赞', '已收藏', '已关注']),
    )
  })
})
