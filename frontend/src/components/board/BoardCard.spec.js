// @vitest-environment jsdom

import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import BoardCard from './BoardCard.vue'

function mountCard(board = {}) {
  return mount(BoardCard, {
    props: {
      board: {
        id: 1,
        name: '综合交流',
        slug: 'general',
        description: '校园综合讨论区',
        post_count: 12,
        moderator: { username: 'mod' },
        ...board,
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

describe('BoardCard', () => {
  it('renders the board summary and post count', () => {
    const wrapper = mountCard()

    expect(wrapper.text()).toContain('综合交流')
    expect(wrapper.text()).toContain('校园综合讨论区')
    expect(wrapper.text()).toContain('12 帖子')
    expect(wrapper.text()).toContain('版主: mod')
  })

  it('derives a stable tone class from the board identity', () => {
    const wrapper = mountCard({ id: 6 })

    expect(wrapper.classes()).toContain('board-card--tone-6')
  })
})