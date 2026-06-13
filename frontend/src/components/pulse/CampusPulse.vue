<template>
  <div class="pulse-panel panel">
    <div class="pulse-header">
      <h2 class="pulse-title">校园脉搏</h2>
      <span class="pulse-hint">近 24h 热词</span>
    </div>
    <div v-if="loading" class="pulse-status">加载中...</div>
    <div v-else-if="!words.length" class="pulse-status">暂无热词数据</div>
    <canvas v-else ref="canvasRef" class="pulse-canvas" />
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { fetchPulse } from '../../api/pulse.js'

const words = ref([])
const loading = ref(true)
const canvasRef = ref(null)

async function renderCloud(data) {
  const canvas = canvasRef.value
  if (!canvas || !data.length) return

  canvas.width = canvas.offsetWidth || 300
  canvas.height = 200

  const maxWeight = data[0].weight || 1

  const wc = await import('wordcloud')
  const WordCloud = wc.default || wc
  WordCloud(canvas, {
    list: data.map(d => [d.word, d.weight]),
    gridSize: 6,
    weightFactor: s => Math.max(11, (s / maxWeight) * 48),
    fontFamily: 'Bugatti Display, Avenir Next, Helvetica Neue, sans-serif',
    color: (_word, weight) => {
      const ratio = weight / maxWeight
      const v = Math.round(100 + ratio * 155)
      return `rgb(${v},${v},${v})`
    },
    backgroundColor: 'transparent',
    rotateRatio: 0.25,
    rotationSteps: 2,
    shrinkToFit: true,
    drawOutOfBound: false,
  })
}

onMounted(async () => {
  try {
    const data = await fetchPulse()
    words.value = Array.isArray(data) ? data : []
    if (words.value.length) {
      await nextTick()
      await renderCloud(words.value)
    }
  } catch {
    words.value = []
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.pulse-panel {
  padding: var(--space-6);
  background: var(--color-surface);
}

.pulse-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
}

.pulse-title {
  margin: 0;
  font-size: var(--text-lg);
  font-weight: 400;
  letter-spacing: 1.4px;
  text-transform: uppercase;
}

.pulse-hint {
  font-size: 0.82rem;
  color: var(--color-text-muted);
  font-family: var(--font-mono);
  letter-spacing: 1.4px;
}

.pulse-canvas {
  display: block;
  width: 100%;
}

.pulse-status {
  font-size: 0.9rem;
  color: var(--color-text-secondary);
  padding: 12px 0;
}
</style>
