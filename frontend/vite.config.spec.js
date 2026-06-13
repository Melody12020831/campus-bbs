import { describe, expect, it } from 'vitest'
import config from './vite.config'

describe('vite dev proxy', () => {
  it('forwards API and media requests to the Django dev server', () => {
    expect(config.server.proxy['/api']).toBe('http://127.0.0.1:8000')
    expect(config.server.proxy['/media']).toBe('http://127.0.0.1:8000')
  })
})
