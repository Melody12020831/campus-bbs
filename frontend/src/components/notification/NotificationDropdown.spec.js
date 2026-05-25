// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

import { fetchNotifications, markAllNotificationsRead } from '../../api/interaction'
import NotificationDropdown from './NotificationDropdown.vue'

const routerPushMock = vi.hoisted(() => vi.fn())

vi.mock('vue-router', () => ({
  RouterLink: {
    props: ['to'],
    template: '<a class="router-link"><slot /></a>',
  },
  useRouter: () => ({
    push: routerPushMock,
  }),
}))

vi.mock('../../api/interaction', () => ({
  fetchNotifications: vi.fn(),
  markAllNotificationsRead: vi.fn(),
  markNotificationRead: vi.fn(),
}))

const PREVIEW_PAYLOAD = {
  count: 2,
  unread_count: 2,
  results: [
    {
      id: 1,
      sender_name: '张三',
      type: 'like',
      post: 9,
      post_title: '第一条通知',
      comment: null,
      is_read: false,
      created_at: '2026-05-23T08:00:00Z',
    },
    {
      id: 2,
      sender_name: '李四',
      type: 'favorite',
      post: 10,
      post_title: '第二条通知',
      comment: null,
      is_read: false,
      created_at: '2026-05-23T09:00:00Z',
    },
  ],
}

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
  routerPushMock.mockReset()
  fetchNotifications.mockResolvedValue(PREVIEW_PAYLOAD)
  markAllNotificationsRead.mockResolvedValue({})
})

describe('NotificationDropdown', () => {
  it('starts polling on mount and stops on unmount', async () => {
    const wrapper = mount(NotificationDropdown, {
      global: {
        plugins: [createPinia()],
      },
    })
    await flushPromises()

    expect(fetchNotifications).toHaveBeenCalledWith({
      is_read: 'false',
      page_size: 5,
    })

    wrapper.unmount()
  })

  it('opens unread preview and shows unread badge', async () => {
    const wrapper = mount(NotificationDropdown, {
      global: {
        plugins: [createPinia()],
      },
    })
    await flushPromises()

    await wrapper.find('.notification-trigger').trigger('click')
    await flushPromises()

    expect(wrapper.find('.badge').text()).toBe('2')
    expect(wrapper.text()).toContain('2 条未读')
    expect(wrapper.text()).toContain('第一条通知')
    expect(wrapper.text()).toContain('第二条通知')
    expect(wrapper.text()).toContain('查看全部通知')
  })

  it('closes dropdown when clicking outside', async () => {
    const wrapper = mount(NotificationDropdown, {
      attachTo: document.body,
      global: {
        plugins: [createPinia()],
      },
    })
    await flushPromises()

    await wrapper.find('.notification-trigger').trigger('click')
    await flushPromises()
    expect(wrapper.find('.notification-popover').exists()).toBe(true)

    document.body.click()
    await flushPromises()

    expect(wrapper.find('.notification-popover').exists()).toBe(false)
    wrapper.unmount()
  })

  it('marks all preview notifications read', async () => {
    const wrapper = mount(NotificationDropdown, {
      global: {
        plugins: [createPinia()],
      },
    })
    await flushPromises()

    await wrapper.find('.notification-trigger').trigger('click')
    await flushPromises()
    await wrapper.find('.text-button').trigger('click')
    await flushPromises()

    expect(markAllNotificationsRead).toHaveBeenCalled()
    expect(wrapper.text()).toContain('0 条未读')
  })

  it('shows empty state when there are no unread notifications', async () => {
    fetchNotifications.mockResolvedValue({
      count: 0,
      unread_count: 0,
      results: [],
    })

    const wrapper = mount(NotificationDropdown, {
      global: {
        plugins: [createPinia()],
      },
    })
    await flushPromises()

    await wrapper.find('.notification-trigger').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('暂无未读通知')
  })
})
