// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'

import client from '../../api/client'
import * as clientModule from '../../api/client'

vi.mock('vue-router', () => ({
  RouterLink: {
    name: 'RouterLink',
    props: ['to'],
    template: '<a><slot /></a>',
  },
  useRoute: () => ({
    params: {
      id: '1',
    },
  }),
}))

vi.mock('../../api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
  },
  getStoredAccessToken: vi.fn(() => 'test-token'),
}))

const post = {
  id: 1,
  title: 'F3 post detail test',
  body: 'Post body',
  board: {
    name: 'General',
  },
  author: {
    username: 'demo_user',
  },
  is_anonymous: false,
  view_count: 1,
  comment_count: 3,
  created_at: '2026-05-28T07:46:00Z',
}

beforeEach(() => {
  vi.clearAllMocks()
  client.post.mockResolvedValue({})
  client.get.mockImplementation((url) => {
    if (url === '/posts/1/') {
      return Promise.resolve(post)
    }

    if (url === '/posts/1/comments/') {
      return Promise.resolve({
        count: 3,
        next: null,
        results: [
          {
            id: 1,
            parent: null,
            author: { username: '121212' },
            body: '哇！',
            quote: null,
            replies: [
              {
                id: 2,
                parent: 1,
                author: { username: '121212' },
                body: '你说的对',
                quote: { id: 1, author: { username: '121212' }, excerpt: '哇！' },
                replies: [
                  {
                    id: 3,
                    parent: 2,
                    author: { username: '121212' },
                    body: '怎么会出现两个评论？',
                    quote: { id: 2, author: { username: '121212' }, excerpt: '你说的对' },
                    replies: [],
                    created_at: '2026-05-28T07:46:02Z',
                  },
                ],
                created_at: '2026-05-28T07:46:01Z',
              },
            ],
            created_at: '2026-05-28T07:46:00Z',
          },
        ],
      })
    }

    return Promise.resolve({})
  })
})

describe('PostDetailView comments', () => {
  it('does not duplicate replies that are already nested in the comments response', async () => {
    const PostDetailView = (await import('./PostDetailView.vue')).default
    const wrapper = mount(PostDetailView, {
      global: {
        plugins: [createPinia()],
      },
    })

    await flushPromises()

    expect(wrapper.text()).toContain('3 条评论')
    expect(wrapper.text().match(/哇！/g)).toHaveLength(2)
    expect(wrapper.text().match(/你说的对/g)).toHaveLength(2)
    expect(wrapper.text().match(/怎么会出现两个评论？/g)).toHaveLength(1)
  })

  it('does not request comments after the post request returns 404', async () => {
    client.get.mockImplementation((url) => {
      if (url === '/posts/1/') {
        const error = new Error('No Post matches the given query.')
        error.status = 404
        error.response = { status: 404, data: { detail: 'No Post matches the given query.' } }
        return Promise.reject(error)
      }
      return Promise.resolve({})
    })

    const PostDetailView = (await import('./PostDetailView.vue')).default
    const wrapper = mount(PostDetailView, {
      global: {
        plugins: [createPinia()],
      },
    })

    await flushPromises()

    expect(wrapper.text()).toContain('帖子不存在或已被删除。')
    expect(client.get).not.toHaveBeenCalledWith('/posts/1/comments/', expect.anything())
  })

  it('toggles favorite through the interaction API when the action bar emits favorite', async () => {
    vi.spyOn(clientModule, 'getStoredAccessToken').mockReturnValue('test-token')
    client.get.mockImplementation((url) => {
      if (url === '/posts/1/') return Promise.resolve(post)
      if (url === '/posts/1/comments/') return Promise.resolve({ count: 0, next: null, results: [] })
      if (url === '/interactions/favorites/') return Promise.resolve({ count: 0, next: null, results: [] })
      return Promise.resolve({})
    })
    client.post.mockResolvedValue({ id: 7, post: 1 })

    const PostDetailView = (await import('./PostDetailView.vue')).default
    const wrapper = mount(PostDetailView, {
      global: {
        plugins: [createPinia()],
      },
    })

    await flushPromises()
    await wrapper.findAll('.action-button')[1].trigger('click')
    await flushPromises()

    expect(client.post).toHaveBeenCalledWith('/interactions/favorites/', { post: 1 })
    expect(wrapper.text()).toContain('已收藏')
  })
})
