import { readFileSync } from 'fs'
import { globSync } from 'glob'

const patterns = process.argv.slice(2)
if (patterns.length === 0) {
  console.error('Usage: node scripts/comment-coverage.mjs <glob-pattern> [<glob-pattern> ...]')
  process.exit(1)
}

const files = patterns.flatMap(p => globSync(p, { ignore: ['**/node_modules/**'] }))

let totalLines = 0
let commentLines = 0

for (const file of files) {
  const content = readFileSync(file, 'utf-8')
  const lines = content.split('\n')
  totalLines += lines.length

  const ext = file.split('.').pop()
  const singleLine = ext === 'vue' ? ['//'] : ['//']
  const multiLine = [['/*', '*/']]

  let inBlock = false
  for (const line of lines) {
    const trimmed = line.trim()
    if (!trimmed) continue

    if (inBlock) {
      commentLines++
      if (trimmed.includes('*/')) inBlock = false
      continue
    }

    if (trimmed.startsWith('//') || trimmed.startsWith('*')) {
      commentLines++
      continue
    }

    if (trimmed.startsWith('/*')) {
      commentLines++
      if (!trimmed.includes('*/')) inBlock = true
      continue
    }
  }
}

const pct = totalLines === 0 ? 0 : ((commentLines / totalLines) * 100).toFixed(1)
console.log(`Comment coverage: ${pct}% (${commentLines}/${totalLines} lines)`)
if (parseFloat(pct) < 3) {
  console.error(`FAILED: minimum 3% comment coverage required (got ${pct}%)`)
  process.exit(1)
}
