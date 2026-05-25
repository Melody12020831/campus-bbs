import client from './client'

/**
 * 获取通知列表，支持分页、类型筛选和已读状态筛选。
 */
export function fetchNotifications(params = {}) {
  return client.get('/interactions/notifications/', { params })
}

/**
 * 后端当前使用 POST，文档约定为 PATCH；这里兼容两种实现，避免联调时被方法差异卡住。
 */
export async function markNotificationRead(notificationId) {
  try {
    return await client.patch(`/interactions/notifications/${notificationId}/read/`)
  } catch (error) {
    if (error?.status !== 405) {
      throw error
    }
    return client.post(`/interactions/notifications/${notificationId}/read/`)
  }
}

/**
 * 将当前用户的全部通知标记为已读。
 */
export function markAllNotificationsRead() {
  return client.post('/interactions/notifications/read-all/')
}

/**
 * 点赞或取消点赞帖子/评论。
 */
export function toggleLike(targetType, targetId) {
  return client.post('/interactions/like/', {
    target_type: targetType,
    target_id: targetId,
  })
}

/**
 * 关注或取消关注用户。
 */
export function toggleFollow(userId) {
  return client.post('/interactions/follow/', {
    user_id: userId,
  })
}

/**
 * 收藏帖子。
 */
export function addFavorite(postId) {
  return client.post('/interactions/favorites/', {
    post: postId,
  })
}

/**
 * 获取当前用户收藏列表。
 */
export function fetchFavorites(params = {}) {
  return client.get('/interactions/favorites/', { params })
}

/**
 * 按收藏记录 ID 取消收藏。
 */
export function removeFavorite(favoriteId) {
  return client.delete(`/interactions/favorites/${favoriteId}/`)
}
