// @vitest-environment jsdom

import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import CommentItem from './CommentItem.vue'

function mountItem(comment = {}) {
  return mount(CommentItem, {
    props: {
      comment: {
        id: 1,
        body: '评论正文',
        created_at: '2026-05-23T08:30:00Z',
        like_count: 3,
        liked: false,
        is_anonymous: false,
        author: { nickname: 'Alice', username: 'alice' },
        quote: {
          id: 2,
          excerpt: '被引用内容',
          is_anonymous: false,
          author: { username: 'bob' },
        },
        replies: [],
        ...comment,
      },
      nested: false,
      isCommentAnimating: () => false,
    },
  })
}

describe('CommentItem', () => {
  it('renders author, quote, body, and action labels', () => {
    const wrapper = mountItem()

    expect(wrapper.text()).toContain('Alice')
    expect(wrapper.text()).toContain('bob: 被引用内容')
    expect(wrapper.text()).toContain('评论正文')
    expect(wrapper.text()).toContain('赞 3')
    expect(wrapper.text()).toContain('回复')
    expect(wrapper.text()).toContain('举报')
  })

  it('emits like, reply, and report events from the action buttons', async () => {
    const wrapper = mountItem()

    await wrapper.find('.inline-action').trigger('click')
    await wrapper.find('.reply-button').trigger('click')
    await wrapper.find('.report-button').trigger('click')

    expect(wrapper.emitted('like')?.[0][0].id).toBe(1)
    expect(wrapper.emitted('reply')?.[0][0].id).toBe(1)
    expect(wrapper.emitted('report')?.[0][0].id).toBe(1)
  })

  it('shows anonymous display text and nested layout when requested', () => {
    const wrapper = mountItem({
      is_anonymous: true,
      author: null,
      replies: [{ id: 3, body: '子回复', is_anonymous: true, replies: [] }],
    })

    expect(wrapper.text()).toContain('匿名 #1')
    expect(wrapper.find('.avatar').text()).toBe('?')
    expect(wrapper.find('.comment-item--nested').exists()).toBe(true)
  })
})