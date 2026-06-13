// @vitest-environment jsdom

import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import ActionBar from './ActionBar.vue'

function mountBar(props = {}) {
  return mount(ActionBar, {
    props: {
      liked: false,
      likeCount: 2,
      favorited: false,
      busyTarget: '',
      likeAnimating: false,
      favoriteAnimating: false,
      ...props,
    },
  })
}

describe('ActionBar', () => {
  it('renders like, favorite, and report actions', () => {
    const wrapper = mountBar()

    expect(wrapper.text()).toContain('赞 2')
    expect(wrapper.text()).toContain('收藏')
    expect(wrapper.text()).toContain('举报')
  })

  it('marks active states and emits action events', async () => {
    const wrapper = mountBar({ liked: true, favorited: true, likeCount: 9 })

    expect(wrapper.findAll('.action-button')[0].classes()).toContain('active')
    expect(wrapper.findAll('.action-button')[1].classes()).toContain('active')

    await wrapper.findAll('.action-button')[0].trigger('click')
    await wrapper.findAll('.action-button')[1].trigger('click')
    await wrapper.findAll('.action-button')[2].trigger('click')

    expect(wrapper.emitted('like')).toHaveLength(1)
    expect(wrapper.emitted('favorite')).toHaveLength(1)
    expect(wrapper.emitted('report')).toHaveLength(1)
  })

  it('disables the matching busy target only', () => {
    const wrapper = mountBar({ busyTarget: 'favorite' })

    expect(wrapper.findAll('.action-button')[0].attributes('disabled')).toBeUndefined()
    expect(wrapper.findAll('.action-button')[1].attributes('disabled')).toBeDefined()
    expect(wrapper.findAll('.action-button')[2].attributes('disabled')).toBeUndefined()
  })
})