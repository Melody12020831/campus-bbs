import { describe, expect, it } from 'vitest'

import {
  buildStandaloneDemoPrompt,
  extractHtmlDocument,
  resolveGeminiModel,
} from './gemini.js'

describe('buildStandaloneDemoPrompt', () => {
  it('requires a single standalone HTML file with inline CSS for review-only demos', () => {
    const prompt = buildStandaloneDemoPrompt({
      pageKey: 'desktop-home',
      briefText: 'Campus BBS redesign brief',
    })

    expect(prompt).toContain('standalone HTML + CSS')
    expect(prompt).toContain('single self-contained HTML file')
    expect(prompt).toContain('<style>')
    expect(prompt).toContain('review artifact only')
    expect(prompt).toContain('Do not output Markdown fences')
  })
})

describe('extractHtmlDocument', () => {
  it('extracts HTML from a fenced code block', () => {
    const html = extractHtmlDocument(`
Here is your demo.

\`\`\`html
<!doctype html>
<html>
  <body>demo</body>
</html>
\`\`\`
`)

    expect(html).toContain('<!doctype html>')
    expect(html).toContain('<body>demo</body>')
  })

  it('accepts a raw HTML document without code fences', () => {
    const html = extractHtmlDocument('<!doctype html><html><body>demo</body></html>')

    expect(html).toContain('<html>')
    expect(html).toContain('</html>')
  })
})

describe('resolveGeminiModel', () => {
  it('maps the user-facing gemini-3.1-pro alias to an available pro model', () => {
    const resolved = resolveGeminiModel('gemini-3.1-pro', [
      'gemini-2.5-flash',
      'gemini-3-pro-preview',
      'gemini-3.1-flash-image-preview',
    ])

    expect(resolved).toBe('gemini-3-pro-preview')
  })
})
