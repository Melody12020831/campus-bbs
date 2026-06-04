// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

import { createPost, fetchBoards, fetchPost, updatePost, uploadImage } from '../../api/post'

const routerPushMock = vi.hoisted(() => vi.fn())
const routeRef = vi.hoisted(() => ({ params: {}, name: 'post-create' }))

vi.mock('vue-router', () => ({
  useRouter: () => ({ push: routerPushMock, back: vi.fn() }),
  useRoute: () => routeRef,
}))

vi.mock('../../api/post', () => ({
  fetchBoards: vi.fn(),
  fetchPost: vi.fn(),
  fetchPosts: vi.fn(),
  createPost: vi.fn(),
  updatePost: vi.fn(),
  uploadImage: vi.fn(),
  deletePost: vi.fn(),
}))

vi.mock('md-editor-v3', () => ({
  MdEditor: {
    name: 'MdEditor',
    props: ['modelValue', 'language', 'theme', 'preview', 'toolbars', 'showCodeRowNumber', 'placeholder'],
    emits: ['update:modelValue', 'onUploadImg'],
    template: '<textarea :value="modelValue" @input="$emit(\'update:modelValue\', $event.target.value)" />',
  },
  DropdownToolbar: {
    name: 'DropdownToolbar',
    template: '<div class="dropdown-toolbar"><slot name="trigger" /><slot name="overlay" /></div>',
  },
}))

const BOARDS = [
  { id: 1, name: '综合交流', slug: 'general', description: '校园综合讨论' },
  { id: 2, name: '学习互助', slug: 'study', description: '' },
]

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
  routerPushMock.mockReset()
  routeRef.params = {}
  routeRef.name = 'post-create'
  fetchBoards.mockResolvedValue(BOARDS)
})

async function mountEditor() {
  const PostCreateView = (await import('./PostCreateView.vue')).default
  const wrapper = mount(PostCreateView)
  await flushPromises()
  return wrapper
}

describe('PostCreateView', () => {
  it('loads and renders board options', async () => {
    const wrapper = await mountEditor()
    const options = wrapper.findAll('select option')
    expect(options.length).toBe(3)
    expect(options[0].text()).toBe('— 请选择发帖板块 —')
    expect(options[0].attributes('disabled')).toBeDefined()
    expect(options[1].text()).toContain('综合交流')
    expect(options[2].text()).toContain('学习互助')
  })

  it('shows warning when no boards available', async () => {
    fetchBoards.mockResolvedValueOnce([])
    const wrapper = await mountEditor()
    expect(wrapper.text()).toContain('暂无可用板块')
  })

  it('disables publish button when form is incomplete', async () => {
    const wrapper = await mountEditor()
    const publishBtn = wrapper.find('button[type="submit"]')
    expect(publishBtn.attributes('disabled')).toBeDefined()
  })

  it('submits post and navigates to home on publish', async () => {
    createPost.mockResolvedValueOnce({ id: 10 })
    const wrapper = await mountEditor()

    await wrapper.find('select').setValue(1)
    await wrapper.find('input[type="text"]').setValue('测试标题啦')
    await wrapper.find('textarea').setValue('这是正文内容')
    await flushPromises()

    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(createPost).toHaveBeenCalledWith({
      board_id: 1,
      title: '测试标题啦',
      body: '这是正文内容',
      is_anonymous: false,
      is_draft: false,
    })
    expect(routerPushMock).toHaveBeenCalledWith({ name: 'home' })
  })

  it('saves draft and navigates to profile drafts tab', async () => {
    createPost.mockResolvedValueOnce({ id: 11 })
    const wrapper = await mountEditor()

    await wrapper.find('select').setValue(2)
    await wrapper.find('input[type="text"]').setValue('草稿标题')
    await wrapper.find('textarea').setValue('草稿内容')
    await flushPromises()

    const draftBtn = wrapper.findAll('button').find((b) => b.text().includes('保存草稿'))
    await draftBtn.trigger('click')
    await flushPromises()

    expect(createPost).toHaveBeenCalledWith(
      expect.objectContaining({ is_draft: true }),
    )
    expect(routerPushMock).toHaveBeenCalledWith({ name: 'profile', query: { tab: 'drafts' } })
  })

  it('loads existing post in edit mode', async () => {
    routeRef.params = { id: '5' }
    fetchPost.mockResolvedValueOnce({
      id: 5,
      board: { id: 1 },
      title: '已有标题',
      body: '已有内容',
      is_anonymous: true,
      is_draft: false,
    })

    const wrapper = await mountEditor()

    expect(fetchPost).toHaveBeenCalledWith('5')
    expect(wrapper.find('input[type="text"]').element.value).toBe('已有标题')
    expect(wrapper.text()).toContain('编辑帖子')
  })

  it('displays title character count', async () => {
    const wrapper = await mountEditor()
    await wrapper.find('input[type="text"]').setValue('短标题')
    await flushPromises()

    expect(wrapper.text()).toContain('3 / 100')
  })
})
