import client from './client'

export function fetchBoards() {
  return client.get('/posts/boards/')
}

export function fetchPosts(params = {}) {
  return client.get('/posts/', { params })
}

export function fetchPost(id) {
  return client.get(`/posts/${id}/`)
}

export function createPost(data) {
  return client.post('/posts/', data)
}

export function updatePost(id, data) {
  return client.put(`/posts/${id}/`, data)
}

export function deletePost(id) {
  return client.delete(`/posts/${id}/`)
}

export function uploadImage(file) {
  const fd = new FormData()
  fd.append('image', file)
  return client.post('/posts/upload/', fd)
}

export function fetchUserProfile(userId) {
  return client.get(`/auth/users/${userId}/`)
}
