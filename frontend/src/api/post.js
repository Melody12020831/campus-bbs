import client from './client'

/** 获取所有版块列表 */
export function fetchBoards() {
  return client.get('/posts/boards/')
}

/** 获取帖子列表，支持分页/排序/版块筛选参数 */
export function fetchPosts(params = {}) {
  return client.get('/posts/', { params })
}

/** 根据 ID 获取单篇帖子的详情 */
export function fetchPost(id) {
  return client.get(`/posts/${id}/`)
}

/** 创建新帖子 */
export function createPost(data) {
  return client.post('/posts/', data)
}

/** 编辑已有帖子 */
export function updatePost(id, data) {
  return client.put(`/posts/${id}/`, data)
}

/** 删除指定帖子 */
export function deletePost(id) {
  return client.delete(`/posts/${id}/`)
}

/** 上传图片，返回图片 URL */
export function uploadImage(file) {
  const fd = new FormData()
  fd.append('image', file)
  return client.post('/posts/upload/', fd)
}

/** 获取指定用户的公开资料 */
export function fetchUserProfile(userId) {
  return client.get(`/auth/users/${userId}/`)
}
