<template>
  <teleport to="body">
    <div v-if="open" class="tour-backdrop" @click.self="handleSkip">
      <div class="tour-card panel" role="dialog" aria-modal="true" aria-label="新手引导">
        <header class="tour-header">
          <span class="tour-step-indicator">{{ current + 1 }} / {{ steps.length }}</span>
          <button type="button" class="tour-close" @click="handleSkip">跳过</button>
        </header>

        <div class="tour-body">
          <div class="tour-icon">{{ steps[current].icon }}</div>
          <h2 class="tour-title">{{ steps[current].title }}</h2>
          <p class="tour-desc">{{ steps[current].desc }}</p>
        </div>

        <footer class="tour-footer">
          <button
            v-if="current > 0"
            type="button"
            class="secondary-button"
            @click="prev"
          >
            上一步
          </button>
          <span v-else />
          <button
            type="button"
            class="primary-button"
            @click="current < steps.length - 1 ? next() : finish()"
          >
            {{ current < steps.length - 1 ? '下一步' : '开始使用' }}
          </button>
        </footer>

        <div class="tour-dots">
          <span
            v-for="(_, idx) in steps"
            :key="idx"
            class="tour-dot"
            :class="{ active: idx === current }"
          />
        </div>
      </div>
    </div>
  </teleport>
</template>

<script setup>
import { ref } from 'vue'

/** Whether the tour dialog is visible. */
const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
})

/** Emit close when user skips or finishes the tour. */
const emit = defineEmits(['close'])

const current = ref(0)

/** Step definitions (icon, title, description) for each tour page. */
const steps = [
  {
    icon: '👋',
    title: '欢迎来到校园论坛',
    desc: '这里是 Campus BBS，一个属于校园师生的交流平台。接下来带你快速了解核心功能。',
  },
  {
    icon: '📋',
    title: '浏览板块',
    desc: '在首页可以查看所有板块，点击进入你感兴趣的板块，浏览其中的帖子。',
  },
  {
    icon: '✍️',
    title: '发布帖子',
    desc: '点击右上角的「发帖」按钮，选择板块、编辑内容，即可发布你的帖子。支持 Markdown 和图片上传。',
  },
  {
    icon: '🔥',
    title: '发现热帖',
    desc: '首页右侧的「热帖推荐」展示了当前最受欢迎的帖子，支持按周榜、月榜、总榜切换。',
  },
  {
    icon: '👤',
    title: '个人中心',
    desc: '点击右上角用户名进入个人中心，可以编辑资料、查看你的帖子和收藏。',
  },
]

/** Go to the previous step. */
function prev() {
  if (current.value > 0) current.value--
}

/** Go to the next step. */
function next() {
  if (current.value < steps.length - 1) current.value++
}

/** Close the tour without completing. */
function handleSkip() {
  emit('close')
}

/** Complete the tour and close. */
function finish() {
  emit('close')
}
</script>

<style scoped>
.tour-backdrop {
  align-items: center;
  background: rgba(26, 26, 26, 0.32);
  display: flex;
  inset: 0;
  justify-content: center;
  padding: var(--space-4);
  position: fixed;
  z-index: 1100;
}

.tour-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  color: var(--color-text-primary);
  max-width: 440px;
  overflow: hidden;
  width: 100%;
}

.tour-header {
  align-items: center;
  display: flex;
  justify-content: space-between;
  padding: var(--space-4) var(--space-4) 0;
}

.tour-step-indicator {
  color: var(--color-text-muted);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  letter-spacing: 1px;
}

.tour-close {
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  letter-spacing: 1px;
  padding: 4px 8px;
}

.tour-close:hover {
  color: var(--color-text-primary);
}

.tour-body {
  padding: var(--space-6) var(--space-4);
  text-align: center;
}

.tour-icon {
  font-size: 48px;
  line-height: 1;
  margin-bottom: var(--space-4);
}

.tour-title {
  font-size: var(--text-xl);
  font-weight: 600;
  margin: 0 0 var(--space-3);
}

.tour-desc {
  color: var(--color-text-secondary);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  margin: 0;
}

.tour-footer {
  align-items: center;
  display: flex;
  justify-content: space-between;
  padding: 0 var(--space-4) var(--space-4);
}

.tour-dots {
  display: flex;
  gap: 6px;
  justify-content: center;
  padding: 0 var(--space-4) var(--space-4);
}

.tour-dot {
  background: var(--color-border-light);
  border-radius: var(--radius-full);
  height: 6px;
  transition: background 0.2s ease;
  width: 6px;
}

.tour-dot.active {
  background: var(--color-accent);
  width: 18px;
}
</style>
