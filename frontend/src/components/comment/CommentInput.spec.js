// @vitest-environment jsdom

import { describe, expect, it } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

import CommentInput from './CommentInput.vue'

function mountInput(props = {}) {
  return mount(CommentInput, {
    props: {
      submitting: false,
      error: '',
      replyTarget: null,
      allowAnonymous: false,
      resetKey: 0,
      ...props,
    },
  })
}

describe('CommentInput', () => {
  it('shows the normal comment placeholder and anonymous hint by default', () => {
    const wrapper = mountInput()

    expect(wrapper.find('textarea').attributes('placeholder')).toBe('Write a comment...')
    expect(wrapper.text()).toContain('Anonymous comments are unavailable for this post.')
  })

  it('emits submit payload with anonymous flag and reply state', async () => {
    const wrapper = mountInput({ allowAnonymous: true })

    await wrapper.find('textarea').setValue('  测试评论  ')
    await wrapper.find('input[type="checkbox"]').setValue(true)
    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('submit')?.[0][0]).toEqual({
      body: '测试评论',
      is_anonymous: true,
    })
  })

  it('updates the draft from compositionend before submit', async () => {
    const wrapper = mountInput()
    const textarea = wrapper.find('textarea')

    textarea.element.value = '中文输入'
    await textarea.trigger('compositionend')
    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('submit')?.[0][0]).toEqual({
      body: '中文输入',
      is_anonymous: false,
    })
  })

  it('renders reply mode and emits cancel-reply', async () => {
    const wrapper = mountInput({
      replyTarget: {
        id: 8,
        is_anonymous: false,
        author: { username: 'alice' },
      },
    })

    expect(wrapper.find('textarea').attributes('placeholder')).toBe('Write a reply...')
    expect(wrapper.text()).toContain('Replying to alice')

    await wrapper.find('.reply-dismiss').trigger('click')

    expect(wrapper.emitted('cancel-reply')).toHaveLength(1)
  })

  it('clears the draft when resetKey changes', async () => {
    const wrapper = mountInput({ allowAnonymous: true })

    await wrapper.find('textarea').setValue('待清空内容')
    await wrapper.find('input[type="checkbox"]').setValue(true)
    await wrapper.setProps({ resetKey: 1 })
    await flushPromises()

    expect(wrapper.find('textarea').element.value).toBe('')
    expect(wrapper.find('input[type="checkbox"]').element.checked).toBe(false)
  })
})
