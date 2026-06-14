import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const tokens = readFileSync(resolve(__dirname, 'design-tokens.css'), 'utf8')

describe('DESIGN.md visual tokens', () => {
  it('uses the austere black Bugatti-inspired palette as the default frontend theme', () => {
    expect(tokens).toContain('--color-bg: #000000;')
    expect(tokens).toContain('--color-surface: #0D0D0D;')
    expect(tokens).toContain('--color-surface-raised: #141414;')
    expect(tokens).toContain('--color-text-primary: #FFFFFF;')
    expect(tokens).toContain('--color-accent: #60A5FA;')
    expect(tokens).toContain('--color-link: #C3D9F3;')
  })
})
