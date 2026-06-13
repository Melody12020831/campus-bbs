import path from 'node:path'
import { fileURLToPath } from 'node:url'

import {
  PAGE_PRESETS,
  generateHtmlDemo,
  loadBriefText,
  writeHtmlOutput,
} from './gemini.js'

const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)
const repoRoot = path.resolve(__dirname, '../../..')

function parseArgs(argv) {
  const args = {}
  for (let index = 0; index < argv.length; index += 1) {
    const current = argv[index]
    if (!current.startsWith('--')) {
      continue
    }
    const key = current.slice(2)
    const value = argv[index + 1]
    args[key] = value
    index += 1
  }
  return args
}

async function main() {
  const args = parseArgs(process.argv.slice(2))
  const apiKey = args['api-key'] || process.env.GEMINI_API_KEY
  if (!apiKey) {
    throw new Error('Missing Gemini API key. Use --api-key or GEMINI_API_KEY.')
  }

  const pageKey = args.page || 'desktop-home'
  if (!PAGE_PRESETS[pageKey]) {
    throw new Error(`Unsupported --page value: ${pageKey}`)
  }

  const briefPath = args.brief || path.join(repoRoot, 'docs/design/frontend-redesign-brief.md')
  const outPath =
    args.out ||
    path.join(repoRoot, `docs/design/frontend-redesign-samples/gemini-${pageKey}-demo.html`)
  const model = args.model || 'gemini-3.1-pro'

  const briefText = await loadBriefText(briefPath)
  const { html, resolvedModel } = await generateHtmlDemo({
    apiKey,
    model,
    pageKey,
    briefText,
  })

  await writeHtmlOutput(outPath, html)
  process.stdout.write(`${resolvedModel}\n${outPath}\n`)
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`)
  process.exitCode = 1
})
