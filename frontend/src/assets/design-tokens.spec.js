import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const tokens = readFileSync(resolve(__dirname, 'design-tokens.css'), 'utf8')

describe('DESIGN.md visual tokens', () => {
  it('uses the austere black Bugatti-inspired palette as the default dark theme', () => {
    expect(tokens).toContain('--color-bg: #000000;')
    expect(tokens).toContain('--color-surface: #0D0D0D;')
    expect(tokens).toContain('--color-surface-raised: #141414;')
    expect(tokens).toContain('--color-text-primary: #FFFFFF;')
    expect(tokens).toContain('--color-accent: #60A5FA;')
    expect(tokens).toContain('--color-link: #C3D9F3;')
  })

  it('provides a white light theme with WCAG-AA-compliant text contrast', () => {
    expect(tokens).toContain('[data-theme="light"]')
    expect(tokens).toContain('--color-bg: #FFFFFF;')
    expect(tokens).toContain('--color-surface: #F8F8F8;')
    expect(tokens).toContain('--color-text-primary: #111111;')
    // accent dark enough for 4.5:1 on white (#2563EB ≈ 5.2:1)
    expect(tokens).toContain('--color-accent: #2563EB;')
    expect(tokens).toContain('--color-link: #1D4ED8;')
    // functional colors — saturated for light backgrounds
    expect(tokens).toContain('--color-danger: #B91C1C;')
    expect(tokens).toContain('--color-success: #15803D;')
  })

  it('separates dark and light themes with distinct color-scheme declarations', () => {
    expect(tokens).toMatch(/\[data-theme="dark"\][^}]*color-scheme:\s*dark/s)
    expect(tokens).toMatch(/\[data-theme="light"\][^}]*color-scheme:\s*light/s)
  })
})
