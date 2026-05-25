// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

import { markNotificationRead } from '../../api/interaction'
import { useInteractionStore } from '../../stores/interaction'
import NotificationItem from './NotificationItem.vue'

const routerPushMock = vi.hoisted(() => vi.fn())

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push: routerPushMock,
  }),
}))

vi.mock('../../api/interaction', () => ({
  markNotificationRead: vi.fn(),
}))

function createNotification(overrides = {}) {
  return {
    id: 1,
    sender_name: '张三',
    type: 'comment',
    post: 12,
    post_title: '测试帖子',
    comment: 34,
    is_read: false,
    created_at: '2026-05-23T08:30:00Z',
    ...overrides,
  }
}

function mountItem(notification = createNotification()) {
  return mount(NotificationItem, {
    props: {
      notification,
    },
    global: {
      plugins: [createPinia()],
    },
  })
}

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
  routerPushMock.mockReset()
})

describe('NotificationItem', () => {
  it('renders notification type, title, sender action, and unread state', () => {
    const wrapper = mountItem()

    expect(wrapper.classes()).toContain('is-unread')
    expect(wrapper.text()).toContain('评论')
    expect(wrapper.text()).toContain('测试帖子')
    expect(wrapper.text()).toContain('张三 评论了你的帖子')
    expect(wrapper.text()).toContain('标记已读')
  })

  it('uses system fallback when notification has no sender or post', () => {
    const wrapper = mountItem(createNotification({
      sender_name: '',
      type: 'system',
      post: null,
      post_title: '',
      comment: null,
    }))

    expect(wrapper.text()).toContain('系统')
    expect(wrapper.text()).toContain('系统通知')
    expect(wrapper.text()).toContain('系统 发送了一条系统通知')
  })

  it('marks unread notification read from the item action', async () => {
    markNotificationRead.mockResolvedValueOnce({})
    const wrapper = mountItem()
    const store = useInteractionStore()
    store.notifications = [createNotification()]
    store.previewNotifications = [createNotification()]
    store.unreadCount = 1

    await wrapper.find('.mark-read-button').trigger('click')
    await flushPromises()

    expect(markNotificationRead).toHaveBeenCalledWith(1)
    expect(wrapper.emitted('read')?.[0]).toEqual([1])
    expect(store.unreadCount).toBe(0)
  })

  it('marks read and navigates to post comment when opened', async () => {
    markNotificationRead.mockResolvedValueOnce({})
    const wrapper = mountItem()
    const store = useInteractionStore()
    store.notifications = [createNotification()]
    store.unreadCount = 1

    await wrapper.find('.notification-main').trigger('click')
    await flushPromises()

    expect(markNotificationRead).toHaveBeenCalledWith(1)
    expect(routerPushMock).toHaveBeenCalledWith({
      path: '/post/12',
      hash: '#comment-34',
    })
    expect(wrapper.emitted('opened')?.[0][0].id).toBe(1)
  })

  it('opens read system notification without marking it again', async () => {
    const wrapper = mountItem(createNotification({
      is_read: true,
      post: null,
      post_title: '',
      comment: null,
      type: 'system',
    }))

    await wrapper.find('.notification-main').trigger('click')
    await flushPromises()

    expect(markNotificationRead).not.toHaveBeenCalled()
    expect(routerPushMock).toHaveBeenCalledWith({ name: 'notifications' })
  })
})
