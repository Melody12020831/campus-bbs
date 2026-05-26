// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'

import client from './client'
import {
  createPost,
  deletePost,
  fetchBoards,
  fetchPost,
  fetchPosts,
  fetchUserProfile,
  updatePost,
  uploadImage,
} from './post'

vi.mock('./client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}))

beforeEach(() => {
  vi.clearAllMocks()
})

describe('post api', () => {
  it('fetchBoards calls GET /posts/boards/', async () => {
    const boards = [{ id: 1, name: '综合', slug: 'general' }]
    client.get.mockResolvedValueOnce(boards)

    const result = await fetchBoards()

    expect(client.get).toHaveBeenCalledWith('/posts/boards/')
    expect(result).toEqual(boards)
  })

  it('fetchPosts passes query params', async () => {
    const payload = { results: [], count: 0 }
    client.get.mockResolvedValueOnce(payload)

    await fetchPosts({ author: 1, is_draft: 'false', page: 2 })

    expect(client.get).toHaveBeenCalledWith('/posts/', {
      params: { author: 1, is_draft: 'false', page: 2 },
    })
  })

  it('fetchPost calls GET /posts/:id/', async () => {
    const post = { id: 5, title: '测试帖子' }
    client.get.mockResolvedValueOnce(post)

    const result = await fetchPost(5)

    expect(client.get).toHaveBeenCalledWith('/posts/5/')
    expect(result).toEqual(post)
  })

  it('createPost sends POST with payload', async () => {
    const payload = { board_id: 1, title: '新帖', body: '内容', is_draft: false }
    client.post.mockResolvedValueOnce({ id: 10, ...payload })

    await createPost(payload)

    expect(client.post).toHaveBeenCalledWith('/posts/', payload)
  })

  it('updatePost sends PUT with id and payload', async () => {
    const payload = { title: '修改标题' }
    client.put.mockResolvedValueOnce({ id: 3, ...payload })

    await updatePost(3, payload)

    expect(client.put).toHaveBeenCalledWith('/posts/3/', payload)
  })

  it('deletePost sends DELETE with id', async () => {
    client.delete.mockResolvedValueOnce({})

    await deletePost(7)

    expect(client.delete).toHaveBeenCalledWith('/posts/7/')
  })

  it('uploadImage sends FormData with image file', async () => {
    const file = new File(['fake'], 'photo.png', { type: 'image/png' })
    client.post.mockResolvedValueOnce({ url: '/media/posts/abc.png' })

    const result = await uploadImage(file)

    expect(client.post).toHaveBeenCalledTimes(1)
    const [url, fd] = client.post.mock.calls[0]
    expect(url).toBe('/posts/upload/')
    expect(fd).toBeInstanceOf(FormData)
    expect(fd.get('image')).toBe(file)
    expect(result.url).toBe('/media/posts/abc.png')
  })

  it('fetchUserProfile calls GET /auth/users/:id/', async () => {
    const user = { id: 2, username: 'alice' }
    client.get.mockResolvedValueOnce(user)

    const result = await fetchUserProfile(2)

    expect(client.get).toHaveBeenCalledWith('/auth/users/2/')
    expect(result).toEqual(user)
  })
})
