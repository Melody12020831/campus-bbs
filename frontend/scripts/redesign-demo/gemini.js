import { mkdir, readFile, writeFile } from 'node:fs/promises'
import path from 'node:path'

const PAGE_PRESETS = {
  'desktop-home': {
    title: 'Campus BBS desktop home page',
    screen: '1440x1024 desktop canvas',
    requirements: [
      'Sticky top navigation with brand, compact search, notifications, and user chip.',
      'A compact welcome banner instead of a hero.',
      'Two-column content area with board cards on the left and sticky hot-post rankings on the right.',
      'Realistic Chinese forum copy for boards, posts, timestamps, and counts.',
    ],
  },
  'desktop-post-detail': {
    title: 'Campus BBS desktop post detail page',
    screen: '1440x1024 desktop canvas',
    requirements: [
      'Sticky top navigation matching the home page.',
      'Breadcrumb, board tag, title, author metadata, readable serif post body, and action bar.',
      'Comments input and nested replies with subtle hierarchy.',
      'Optional minimal sidebar with related posts or board info.',
    ],
  },
  'mobile-home': {
    title: 'Campus BBS mobile home page',
    screen: '390x844 mobile canvas',
    requirements: [
      'Compact top bar with brand, notifications, avatar, and hamburger menu.',
      'No bottom tab bar.',
      'Compact welcome line, board chips or mini-grid, hot posts, and recent posts feed.',
      'Touch-friendly sizing with realistic Chinese UI copy.',
    ],
  },
  'mobile-post-detail': {
    title: 'Campus BBS mobile post detail page',
    screen: '390x844 mobile canvas',
    requirements: [
      'Compact top bar with back arrow, page context, notifications, and avatar.',
      'Readable serif post body with board tag, title, metadata, and interaction bar.',
      'Comment input and nested reply presentation without a sidebar.',
      'Touch-friendly layout with realistic Chinese UI copy.',
    ],
  },
}

const MODEL_ALIASES = {
  'gemini-3.1-pro': [
    'gemini-3-pro-preview',
    'gemini-3-pro',
    'gemini-2.5-pro',
    'gemini-2.5-pro-preview',
  ],
}

export function buildStandaloneDemoPrompt({ pageKey, briefText }) {
  const preset = PAGE_PRESETS[pageKey]
  if (!preset) {
    throw new Error(`Unsupported pageKey: ${pageKey}`)
  }

  const requirements = preset.requirements.map((item) => `- ${item}`).join('\n')

  return [
    'You are a senior UI prototyper for a Chinese campus forum redesign.',
    `Create a ${preset.title} as a standalone HTML + CSS review artifact.`,
    `Target screen: ${preset.screen}.`,
    '',
    'Project constraints:',
    '- Product: Campus BBS, a practical content-first Chinese campus forum.',
    '- Frontend stack in production: Vue 3 + Vite + Pinia + Vue Router.',
    '- The output in this task is a review artifact only, not production code.',
    '- Match the approved redesign direction: warm off-white background, white cards, muted sage accent, restrained shadows, high readability, and no marketing-style hero.',
    '- Use realistic Chinese UI copy throughout.',
    '- No external CSS frameworks, no CDN assets, and no remote font dependencies.',
    '- Prefer pure HTML + CSS; add tiny inline JavaScript only if it is strictly necessary for the demo.',
    '',
    'Required page structure:',
    requirements,
    '',
    'Output contract:',
    '- Return a single self-contained HTML file.',
    '- Put all CSS inside one <style> block.',
    '- The file must start with <!doctype html> and include <html>, <head>, and <body>.',
    '- Do not output Markdown fences.',
    '- Do not explain the design before or after the file.',
    '',
    'Approved brief:',
    briefText.trim(),
  ].join('\n')
}

export function extractHtmlDocument(text) {
  const trimmed = text.trim()
  const fencedHtml = trimmed.match(/```html\s*([\s\S]*?)```/i)
  if (fencedHtml) {
    return fencedHtml[1].trim()
  }

  const fencedGeneric = trimmed.match(/```\s*([\s\S]*?)```/i)
  if (fencedGeneric) {
    return fencedGeneric[1].trim()
  }

  if (/<html[\s>]/i.test(trimmed) || /<!doctype html>/i.test(trimmed)) {
    return trimmed
  }

  throw new Error('Gemini response did not contain an HTML document.')
}

export function extractGeminiText(responseJson) {
  const parts = responseJson?.candidates?.[0]?.content?.parts
  if (!Array.isArray(parts) || parts.length === 0) {
    throw new Error('Gemini response did not contain text parts.')
  }

  const text = parts
    .map((part) => part?.text)
    .filter(Boolean)
    .join('\n')
    .trim()

  if (!text) {
    throw new Error('Gemini response text was empty.')
  }

  return text
}

export function resolveGeminiModel(requestedModel, availableModels) {
  if (!requestedModel) {
    throw new Error('A Gemini model name is required.')
  }

  if (availableModels.includes(requestedModel)) {
    return requestedModel
  }

  const aliasTargets = MODEL_ALIASES[requestedModel]
  if (aliasTargets) {
    for (const candidate of aliasTargets) {
      if (availableModels.includes(candidate)) {
        return candidate
      }
    }
  }

  const looseMatch = availableModels.find((name) => name.startsWith(requestedModel))
  if (looseMatch) {
    return looseMatch
  }

  return requestedModel
}

export async function listGeminiModels({ apiKey, fetchImpl = fetch }) {
  const url = new URL('https://generativelanguage.googleapis.com/v1beta/models')
  url.searchParams.set('key', apiKey)

  const response = await fetchImpl(url, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
    },
  })

  const payload = await response.json()
  if (!response.ok) {
    throw new Error(payload?.error?.message || `Gemini model listing failed with ${response.status}`)
  }

  return (payload.models || [])
    .map((model) => model.name || '')
    .filter(Boolean)
    .map((name) => name.replace(/^models\//, ''))
}

export async function generateHtmlDemo({
  apiKey,
  model,
  pageKey,
  briefText,
  fetchImpl = fetch,
}) {
  const prompt = buildStandaloneDemoPrompt({ pageKey, briefText })
  const models = await listGeminiModels({ apiKey, fetchImpl })
  const resolvedModel = resolveGeminiModel(model, models)
  const url = new URL(
    `https://generativelanguage.googleapis.com/v1beta/models/${resolvedModel}:generateContent`,
  )
  url.searchParams.set('key', apiKey)

  const response = await fetchImpl(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      contents: [
        {
          role: 'user',
          parts: [{ text: prompt }],
        },
      ],
      generationConfig: {
        temperature: 0.4,
        topP: 0.9,
      },
    }),
  })

  const payload = await response.json()
  if (!response.ok) {
    throw new Error(payload?.error?.message || `Gemini generation failed with ${response.status}`)
  }

  const text = extractGeminiText(payload)
  const html = extractHtmlDocument(text)
  return { html, resolvedModel, prompt }
}

export async function loadBriefText(filePath) {
  return readFile(filePath, 'utf8')
}

export async function writeHtmlOutput(filePath, html) {
  await mkdir(path.dirname(filePath), { recursive: true })
  await writeFile(filePath, html, 'utf8')
}

export { PAGE_PRESETS }
