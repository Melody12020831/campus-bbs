// @vitest-environment jsdom
import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useThemeStore } from './theme'

describe('useThemeStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    document.documentElement.removeAttribute('data-theme')
  })

  it('defaults to dark theme when localStorage is empty', () => {
    const store = useThemeStore()
    expect(store.theme).toBe('dark')
  })

  it('restores saved theme from localStorage', () => {
    localStorage.setItem('theme', 'light')
    const store = useThemeStore()
    expect(store.theme).toBe('light')
  })

  it('init() sets data-theme attribute on <html>', () => {
    const store = useThemeStore()
    store.init()
    expect(document.documentElement.getAttribute('data-theme')).toBe('dark')
  })

  it('init() restores light theme from localStorage onto <html>', () => {
    localStorage.setItem('theme', 'light')
    const store = useThemeStore()
    store.init()
    expect(document.documentElement.getAttribute('data-theme')).toBe('light')
  })

  it('toggle() switches dark → light and persists', () => {
    const store = useThemeStore()
    store.init()
    store.toggle()
    expect(store.theme).toBe('light')
    expect(document.documentElement.getAttribute('data-theme')).toBe('light')
    expect(localStorage.getItem('theme')).toBe('light')
  })

  it('toggle() switches light → dark and persists', () => {
    localStorage.setItem('theme', 'light')
    const store = useThemeStore()
    store.init()
    store.toggle()
    expect(store.theme).toBe('dark')
    expect(document.documentElement.getAttribute('data-theme')).toBe('dark')
    expect(localStorage.getItem('theme')).toBe('dark')
  })

  it('double toggle returns to the original theme', () => {
    const store = useThemeStore()
    store.init()
    store.toggle()
    store.toggle()
    expect(store.theme).toBe('dark')
    expect(document.documentElement.getAttribute('data-theme')).toBe('dark')
  })
})
