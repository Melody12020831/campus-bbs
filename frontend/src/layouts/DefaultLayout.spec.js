// @vitest-environment jsdom

import { describe, expect, it, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'

const routerPushMock = vi.hoisted(() => vi.fn())
const userStoreMock = vi.hoisted(() => ({
  isLoggedIn: true,
  isAdmin: true,
  avatarLabel: '张',
  displayName: '张同学',
  user: { student_id: '20260001' },
  logout: vi.fn(),
}))

vi.mock('vue-router', () => ({
  RouterLink: {
    props: ['to'],
    template: '<a class="router-link"><slot /></a>',
  },
  RouterView: {
    template: '<main data-test="router-view" />',
  },
  useRouter: () => ({
    push: routerPushMock,
  }),
}))

vi.mock('../stores/user', () => ({
  useUserStore: () => userStoreMock,
}))

vi.mock('../stores/theme', () => ({
  useThemeStore: () => ({ theme: 'dark', toggle: vi.fn() }),
}))

vi.mock('../components/notification/NotificationDropdown.vue', () => ({
  default: {
    name: 'NotificationDropdown',
    template: '<button class="notification-stub">通知</button>',
  },
}))

vi.mock('../components/common/ChangePasswordDialog.vue', () => ({
  default: {
    name: 'ChangePasswordDialog',
    props: ['open'],
    template: '<div />',
  },
}))

describe('DefaultLayout redesign navigation', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    userStoreMock.isAdmin = true
  })

  it('shows the admin entry for admin users', async () => {
    const DefaultLayout = (await import('./DefaultLayout.vue')).default
    const wrapper = mount(DefaultLayout)

    expect(wrapper.text()).toContain('管理后台')
  })

  it('keeps global search routed through the existing search page', async () => {
    const DefaultLayout = (await import('./DefaultLayout.vue')).default
    const wrapper = mount(DefaultLayout)

    await wrapper.find('input[type="search"]').setValue('高数')
    await wrapper.find('form').trigger('submit')

    expect(routerPushMock).toHaveBeenCalledWith({
      name: 'search',
      query: { q: '高数' },
    })
  })
})
