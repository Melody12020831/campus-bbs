// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

import { fetchPosts, fetchUserProfile } from '../../api/post'
import { useUserStore } from '../../stores/user'

const routerPushMock = vi.hoisted(() => vi.fn())
const routeRef = vi.hoisted(() => ({ params: { id: '2' }, name: 'user-profile' }))

vi.mock('vue-router', () => ({
  RouterLink: {
    props: ['to'],
    template: '<a class="router-link"><slot /></a>',
  },
  useRouter: () => ({ push: routerPushMock }),
  useRoute: () => routeRef,
}))

vi.mock('../../api/post', () => ({
  fetchPosts: vi.fn(),
  fetchUserProfile: vi.fn(),
}))

vi.mock('../../api/client', () => ({
  default: { get: vi.fn().mockResolvedValue([]) },
}))

const USER_PROFILE = {
  id: 2,
  username: 'alice',
  nickname: 'Alice',
  department: '计算机学院',
  enrollment_year: 2023,
  role: 'user',
  signature: '热爱编程',
  avatar: null,
}

const USER_POSTS = {
  count: 1,
  next: null,
  results: [
    {
      id: 10,
      title: 'Alice的帖子',
      excerpt: '这是摘要',
      created_at: '2026-05-20T10:00:00Z',
      view_count: 42,
      comment_count: 3,
      board: { id: 1, name: '综合' },
      is_pinned: false,
      is_featured: true,
    },
  ],
}

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
  routerPushMock.mockReset()
  routeRef.params = { id: '2' }
  fetchUserProfile.mockResolvedValue(USER_PROFILE)
  fetchPosts.mockResolvedValue(USER_POSTS)
})

async function mountUserView() {
  const UserView = (await import('./UserView.vue')).default
  const wrapper = mount(UserView)
  await flushPromises()
  return wrapper
}

describe('UserView', () => {
  it('renders user profile info', async () => {
    const wrapper = await mountUserView()

    expect(wrapper.text()).toContain('Alice')
    expect(wrapper.text()).toContain('计算机学院')
    expect(wrapper.text()).toContain('2023 级')
    expect(wrapper.text()).toContain('热爱编程')
  })

  it('shows avatar initials when no avatar', async () => {
    const wrapper = await mountUserView()
    expect(wrapper.find('.avatar-initials').text()).toBe('A')
  })

  it('renders user posts', async () => {
    const wrapper = await mountUserView()

    expect(wrapper.text()).toContain('Alice的帖子')
    expect(wrapper.text()).toContain('这是摘要')
    expect(wrapper.text()).toContain('42 浏览')
    expect(wrapper.text()).toContain('3 评论')
  })

  it('shows featured badge', async () => {
    const wrapper = await mountUserView()
    expect(wrapper.find('.feat-badge').exists()).toBe(true)
    expect(wrapper.find('.feat-badge').text()).toBe('精华')
  })

  it('shows follow button for other users', async () => {
    const wrapper = await mountUserView()
    const followBtn = wrapper.find('.follow-button')
    expect(followBtn.exists()).toBe(true)
    expect(followBtn.text()).toBe('+ 关注')
  })

  it('shows "我的主页" link when viewing self', async () => {
    const userStore = useUserStore()
    userStore.user = { id: 2, username: 'alice' }

    const wrapper = await mountUserView()

    expect(wrapper.find('.follow-button').exists()).toBe(false)
    expect(wrapper.text()).toContain('我的主页')
  })

  it('shows posts count in stats', async () => {
    const wrapper = await mountUserView()
    expect(wrapper.text()).toContain('1')
    expect(wrapper.text()).toContain('帖子')
  })

  it('displays error state on load failure', async () => {
    fetchUserProfile.mockRejectedValueOnce(new Error('网络错误'))
    const wrapper = await mountUserView()

    expect(wrapper.text()).toContain('网络错误')
    expect(wrapper.find('.secondary-button').text()).toContain('重新加载')
  })

  it('shows empty state when user has no posts', async () => {
    fetchPosts.mockResolvedValueOnce({ count: 0, next: null, results: [] })
    const wrapper = await mountUserView()

    expect(wrapper.text()).toContain('Ta 还没有发过帖子')
  })

  it('navigates to post detail on click', async () => {
    const wrapper = await mountUserView()
    await wrapper.find('.post-item').trigger('click')

    expect(routerPushMock).toHaveBeenCalledWith('/post/10')
  })

  it('displays correct role label', async () => {
    fetchUserProfile.mockResolvedValueOnce({ ...USER_PROFILE, role: 'admin' })
    const wrapper = await mountUserView()

    expect(wrapper.text()).toContain('管理员')
  })
})
