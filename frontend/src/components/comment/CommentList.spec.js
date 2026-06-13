// @vitest-environment jsdom

import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import CommentList from './CommentList.vue'

describe('CommentList localized states', () => {
  it('renders Chinese labels for count and sort controls', () => {
    const wrapper = mount(CommentList, {
      props: {
        comments: [],
        totalCount: 3,
        sortOrder: 'oldest',
      },
    })

    expect(wrapper.text()).toContain('3 条评论')
    expect(wrapper.text()).toContain('最早')
    expect(wrapper.text()).toContain('最新')
    expect(wrapper.text()).toContain('还没有评论，来说两句？')
  })

  it('renders retry action for errors', () => {
    const wrapper = mount(CommentList, {
      props: {
        error: '加载失败',
      },
    })

    expect(wrapper.text()).toContain('加载失败')
    expect(wrapper.text()).toContain('重试')
  })
})
