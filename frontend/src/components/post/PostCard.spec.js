// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { mount } from '@vue/test-utils'

const routerPushMock = vi.hoisted(() => vi.fn())

vi.mock('vue-router', () => ({
  RouterLink: {
    props: ['to'],
    template: '<a class="router-link-stub"><slot /></a>',
  },
  useRouter: () => ({ push: routerPushMock }),
}))

import PostCard from './PostCard.vue'

beforeEach(() => {
  vi.clearAllMocks()
  routerPushMock.mockReset()
})

function mountCard(post = {}) {
  return mount(PostCard, {
    props: {
      post: {
        id: 12,
        title: '测试帖子',
        created_at: '2026-05-23T08:30:00Z',
        view_count: 18,
        comment_count: 4,
        is_anonymous: false,
        is_pinned: true,
        is_featured: true,
        temp_author_id: 'A7',
        board: {
          name: '综合交流',
          slug: 'general',
        },
        author: { id: 21, nickname: 'Alice', username: 'alice' },
        ...post,
      },
    },
    global: {
      stubs: {
        RouterLink: {
          props: ['to'],
          template: '<a class="router-link-stub"><slot /></a>',
        },
      },
    },
  })
}

describe('PostCard', () => {
  it('renders board, title, badges, and metadata', () => {
    const wrapper = mountCard()

    expect(wrapper.text()).toContain('综合交流')
    expect(wrapper.text()).toContain('测试帖子')
    expect(wrapper.text()).toContain('置顶')
    expect(wrapper.text()).toContain('精')
    expect(wrapper.text()).toContain('Alice')
    expect(wrapper.text()).toContain('18 浏览')
    expect(wrapper.text()).toContain('4 评论')
  })

  it('navigates to the post detail when the card is activated', async () => {
    const wrapper = mountCard()

    await wrapper.trigger('click')

    expect(routerPushMock).toHaveBeenCalledWith({ name: 'post-detail', params: { id: 12 } })
  })

  it('renders anonymous author text when the post is anonymous', () => {
    const wrapper = mountCard({
      is_anonymous: true,
      author: null,
      temp_author_id: 'GUEST-1',
    })

    expect(wrapper.text()).toContain('匿名 GUEST-1')
  })
})