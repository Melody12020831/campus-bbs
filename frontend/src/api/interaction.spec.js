import { afterEach, describe, expect, it, vi } from 'vitest'

import client from './client'
import {
  addFavorite,
  fetchFavorites,
  fetchNotifications,
  markAllNotificationsRead,
  markNotificationRead,
  removeFavorite,
  toggleFollow,
  toggleLike,
} from './interaction'

vi.mock('./client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
}))

afterEach(() => {
  vi.clearAllMocks()
})

describe('interaction api', () => {
  it('fetches notifications with query params', async () => {
    client.get.mockResolvedValueOnce({ results: [] })

    await fetchNotifications({ is_read: 'false', page_size: 5 })

    expect(client.get).toHaveBeenCalledWith('/interactions/notifications/', {
      params: {
        is_read: 'false',
        page_size: 5,
      },
    })
  })

  it('marks notification read with PATCH first', async () => {
    client.patch.mockResolvedValueOnce({})

    await markNotificationRead(8)

    expect(client.patch).toHaveBeenCalledWith('/interactions/notifications/8/read/')
    expect(client.post).not.toHaveBeenCalled()
  })

  it('falls back to POST when read endpoint does not accept PATCH', async () => {
    const methodError = new Error('method not allowed')
    methodError.status = 405
    client.patch.mockRejectedValueOnce(methodError)
    client.post.mockResolvedValueOnce({})

    await markNotificationRead(9)

    expect(client.patch).toHaveBeenCalledWith('/interactions/notifications/9/read/')
    expect(client.post).toHaveBeenCalledWith('/interactions/notifications/9/read/')
  })

  it('does not fallback when PATCH fails for another reason', async () => {
    const authError = new Error('forbidden')
    authError.status = 403
    client.patch.mockRejectedValueOnce(authError)

    await expect(markNotificationRead(10)).rejects.toThrow('forbidden')
    expect(client.post).not.toHaveBeenCalled()
  })

  it('marks all notifications read', async () => {
    client.post.mockResolvedValueOnce({ marked_count: 3 })

    await markAllNotificationsRead()

    expect(client.post).toHaveBeenCalledWith('/interactions/notifications/read-all/')
  })

  it('toggles like with target type and id', async () => {
    client.post.mockResolvedValueOnce({ liked: true, like_count: 4 })

    await toggleLike('post', 12)

    expect(client.post).toHaveBeenCalledWith('/interactions/like/', {
      target_type: 'post',
      target_id: 12,
    })
  })

  it('toggles follow with user id', async () => {
    client.post.mockResolvedValueOnce({ followed: true })

    await toggleFollow(21)

    expect(client.post).toHaveBeenCalledWith('/interactions/follow/', {
      user_id: 21,
    })
  })

  it('creates, lists, and removes favorites', async () => {
    client.post.mockResolvedValueOnce({ id: 31 })
    client.get.mockResolvedValueOnce({ results: [] })
    client.delete.mockResolvedValueOnce({})

    await addFavorite(18)
    await fetchFavorites({ page_size: 100 })
    await removeFavorite(31)

    expect(client.post).toHaveBeenCalledWith('/interactions/favorites/', {
      post: 18,
    })
    expect(client.get).toHaveBeenCalledWith('/interactions/favorites/', {
      params: {
        page_size: 100,
      },
    })
    expect(client.delete).toHaveBeenCalledWith('/interactions/favorites/31/')
  })
})
