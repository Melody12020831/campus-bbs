// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

const fetchPostsMock = vi.hoisted(() => vi.fn())

vi.mock('../../stores/post', () => ({
  usePostStore: () => ({
    posts: [
      { id: 1, title: '第一篇' },
    ],
    postCount: 1,
    hasNextPage: false,
    hasPreviousPage: false,
    currentPage: 1,
    fetchPosts: fetchPostsMock,
  }),
}))

vi.mock('../../components/post/PostCard.vue', () => ({
  default: {
    name: 'PostCard',
    props: ['post'],
    template: '<article class="post-card-stub">{{ post.title }}</article>',
  },
}))

async function mountView() {
  const NewTopicsView = (await import('./NewTopicsView.vue')).default
  const wrapper = mount(NewTopicsView, {
    global: {
      plugins: [createPinia()],
      stubs: {
        RouterLink: {
          template: '<a><slot /></a>',
        },
      },
    },
  })
  await flushPromises()
  return wrapper
}

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
})

describe('NewTopicsView', () => {
  it('loads latest topics on mount and marks 最新 as active', async () => {
    const wrapper = await mountView()

    expect(fetchPostsMock).toHaveBeenCalledWith({ page: 1, ordering: '-created_at' })
    expect(wrapper.text()).toContain('第一篇')
    expect(wrapper.findAll('.sort-tabs button')[0].classes()).toContain('active')
  })

  it('switches ordering tabs and refreshes the list with the matching sort key', async () => {
    const wrapper = await mountView()

    await wrapper.findAll('.sort-tabs button')[1].trigger('click')
    await flushPromises()

    expect(fetchPostsMock).toHaveBeenLastCalledWith({ page: 1, ordering: 'hot_score' })
    expect(wrapper.findAll('.sort-tabs button')[1].classes()).toContain('active')

    await wrapper.findAll('.sort-tabs button')[2].trigger('click')
    await flushPromises()

    expect(fetchPostsMock).toHaveBeenLastCalledWith({ page: 1, ordering: 'comments' })
    expect(wrapper.findAll('.sort-tabs button')[2].classes()).toContain('active')
  })
})