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

/**
 * 校园脉搏组件：Canvas 词云展示近 24h 热词
 */
<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import WordCloud from 'wordcloud'
import { fetchPulse } from '../../api/pulse.js'
import { useThemeStore } from '../../stores/theme.js'

const words = ref([])
const loading = ref(true)
const canvasRef = ref(null)
const themeStore = useThemeStore()

function renderCloud(data) {
  const canvas = canvasRef.value
  if (!canvas || !data.length) return

  // Read dimensions after a layout frame so offsetWidth is reliable
  const w = canvas.getBoundingClientRect().width || canvas.parentElement?.clientWidth || 300
  canvas.width = Math.round(w)
  canvas.height = 220

  const maxWeight = Math.max(...data.map(d => d.weight), 1)
  const isLight = themeStore.theme === 'light'

  WordCloud(canvas, {
    list: data.map(d => [d.word, d.weight]),
    gridSize: Math.max(4, Math.round(w / 50)),
    weightFactor: s => Math.max(14, (s / maxWeight) * Math.min(w / 5, 56)),
    fontFamily: 'Bugatti Display, Avenir Next, Helvetica Neue, sans-serif',
    backgroundColor: isLight ? '#F8F8F8' : '#0D0D0D',
    color: (_word, weight) => {
      const ratio = weight / maxWeight
      if (isLight) {
        // Dark text on light bg: #646464 (low weight, 5.6:1) → #111111 (high weight, 17:1)
        const v = Math.round(100 - ratio * 83)
        return `rgb(${v},${v},${v})`
      } else {
        // Light text on dark bg: mid-gray (low weight) → white (high weight)
        const v = Math.round(120 + ratio * 135)
        return `rgb(${v},${v},${v})`
      }
    },
    rotateRatio: 0.3,
    rotationSteps: 2,
    shrinkToFit: true,
    drawOutOfBound: false,
  })
}

onMounted(async () => {
  try {
    const data = await fetchPulse()
    words.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error('[CampusPulse] fetch error:', err)
    words.value = []
  } finally {
    loading.value = false
  }

  if (!words.value.length) return

  // nextTick flushes the DOM; rAF waits for the browser layout pass
  await nextTick()
  requestAnimationFrame(() => {
    try {
      renderCloud(words.value)
    } catch (err) {
      console.error('[CampusPulse] render error:', err)
    }
  })
})

watch(() => themeStore.theme, () => {
  if (!words.value.length) return
  nextTick().then(() => requestAnimationFrame(() => {
    try {
      renderCloud(words.value)
    } catch (err) {
      console.error('[CampusPulse] render error:', err)
    }
  }))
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
  border-radius: var(--radius-sm);
}

.pulse-status {
  font-size: 0.9rem;
  color: var(--color-text-secondary);
  padding: 12px 0;
}
</style>
