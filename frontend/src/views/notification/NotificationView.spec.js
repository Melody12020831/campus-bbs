// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

import { fetchNotifications, markAllNotificationsRead, markNotificationRead } from '../../api/interaction'
import NotificationView from './NotificationView.vue'

vi.mock('../../api/interaction', () => ({
  fetchNotifications: vi.fn(),
  markAllNotificationsRead: vi.fn(),
  markNotificationRead: vi.fn(),
}))

const NOTIFICATION_PAGE = {
  count: 3,
  next: '/api/interactions/notifications/?page=2',
  previous: null,
  unread_count: 2,
  results: [
    {
      id: 1,
      sender_name: '张三',
      type: 'like',
      post: 8,
      post_title: '点赞通知',
      comment: null,
      is_read: false,
      created_at: '2026-05-23T08:00:00Z',
    },
    {
      id: 2,
      sender_name: '李四',
      type: 'comment',
      post: 9,
      post_title: '评论通知',
      comment: 12,
      is_read: false,
      created_at: '2026-05-23T09:00:00Z',
    },
    {
      id: 3,
      sender_name: '系统',
      type: 'system',
      post: null,
      post_title: '',
      comment: null,
      is_read: true,
      created_at: '2026-05-23T10:00:00Z',
    },
  ],
}

function mountView() {
  return mount(NotificationView, {
    global: {
      plugins: [createPinia()],
      stubs: {
        NotificationItem: {
          props: ['notification'],
          template: '<article class="notification-item">{{ notification.post_title || notification.type }}</article>',
        },
      },
    },
  })
}

function findButtonByText(wrapper, text) {
  return wrapper.findAll('button').find((button) => button.text() === text)
}

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
  fetchNotifications.mockResolvedValue(NOTIFICATION_PAGE)
  markAllNotificationsRead.mockResolvedValue({})
  markNotificationRead.mockResolvedValue({})
})

describe('NotificationView', () => {
  it('loads and renders notification center summary and list', async () => {
    const wrapper = mountView()
    await flushPromises()

    expect(fetchNotifications).toHaveBeenCalledWith({ page: 1 })
    expect(wrapper.text()).toContain('通知中心')
    expect(wrapper.text()).toContain('共 3 条通知，2 条未读')
    expect(wrapper.text()).toContain('点赞通知')
    expect(wrapper.text()).toContain('评论通知')
    expect(wrapper.text()).toContain('system')
  })

  it('filters notifications by type in the page', async () => {
    const wrapper = mountView()
    await flushPromises()

    await findButtonByText(wrapper, '评论').trigger('click')
    await flushPromises()

    expect(fetchNotifications).toHaveBeenLastCalledWith({
      page: 1,
      type: 'comment',
    })
    expect(wrapper.text()).toContain('评论通知')
    expect(wrapper.text()).not.toContain('点赞通知')
  })

  it('filters notifications by unread and read status', async () => {
    const wrapper = mountView()
    await flushPromises()

    await findButtonByText(wrapper, '未读').trigger('click')
    await flushPromises()

    expect(fetchNotifications).toHaveBeenLastCalledWith({
      page: 1,
      is_read: 'false',
    })

    await findButtonByText(wrapper, '已读').trigger('click')
    await flushPromises()

    expect(fetchNotifications).toHaveBeenLastCalledWith({
      page: 1,
      is_read: 'true',
    })
  })

  it('marks all notifications read', async () => {
    const wrapper = mountView()
    await flushPromises()

    await findButtonByText(wrapper, '全部标记已读').trigger('click')
    await flushPromises()

    expect(markAllNotificationsRead).toHaveBeenCalled()
    expect(wrapper.text()).toContain('共 3 条通知，0 条未读')
  })

  it('selects current unread notifications and marks selected notifications read', async () => {
    const wrapper = mountView()
    await flushPromises()

    await findButtonByText(wrapper, '选择当前未读').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('已选择 2 条未读通知')
    expect(wrapper.findAll('input[type="checkbox"]').filter((input) => input.element.checked)).toHaveLength(2)

    await findButtonByText(wrapper, '选中标记已读').trigger('click')
    await flushPromises()

    expect(markNotificationRead).toHaveBeenCalledTimes(2)
    expect(markNotificationRead).toHaveBeenCalledWith(1)
    expect(markNotificationRead).toHaveBeenCalledWith(2)
    expect(wrapper.text()).toContain('共 3 条通知，0 条未读')
    expect(wrapper.text()).toContain('已选择 0 条未读通知')
  })

  it('can clear selected notifications before marking them read', async () => {
    const wrapper = mountView()
    await flushPromises()

    await findButtonByText(wrapper, '选择当前未读').trigger('click')
    await flushPromises()
    await findButtonByText(wrapper, '清空选择').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('已选择 0 条未读通知')
    expect(wrapper.findAll('input[type="checkbox"]').some((input) => input.element.checked)).toBe(false)
    expect(findButtonByText(wrapper, '选中标记已读').attributes('disabled')).toBeDefined()
  })

  it('loads the next page from pagination', async () => {
    const wrapper = mountView()
    await flushPromises()

    await findButtonByText(wrapper, '下一页').trigger('click')
    await flushPromises()

    expect(fetchNotifications).toHaveBeenLastCalledWith({ page: 2 })
  })

  it('renders empty state for current filter', async () => {
    fetchNotifications.mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      unread_count: 0,
      results: [],
    })

    const wrapper = mountView()
    await flushPromises()

    expect(wrapper.text()).toContain('当前筛选下暂无通知')
  })
})
