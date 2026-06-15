<template>
  <RouterLink class="board-card panel" :class="toneClass" :to="{ name: 'board', params: { slug: board.slug } }">
    <div class="board-icon">{{ board.name?.charAt(0) || 'B' }}</div>
    <div class="board-info">
      <h3 class="board-name">{{ board.name }}</h3>
      <p class="board-desc">{{ board.description || '暂无描述' }}</p>
      <div class="board-meta">
        <span>{{ board.post_count ?? board.posts_count ?? 0 }} 帖子</span>
        <span v-if="board.moderator">版主: {{ board.moderator.nickname || board.moderator.username }}</span>
      </div>
    </div>
  </RouterLink>
</template>

/**
 * 版块卡片组件：展示版块名称、描述和帖子数
 */
<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

const props = defineProps({
  board: {
    type: Object,
    required: true,
  },
})

const toneClass = computed(() => {
  const seed = Number(props.board.id) || String(props.board.slug || props.board.name || '1').length
  return `board-card--tone-${((seed - 1) % 6) + 1}`
})
</script>

<style scoped>
.board-card {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: var(--space-4);
  padding: var(--space-5);
  text-decoration: none;
  cursor: pointer;
  background: var(--color-bg);
}

.board-card:hover {
  border-color: var(--color-divider);
  background: var(--color-surface);
}

.board-icon {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 1.1rem;
  color: #FFFFFF;
  background: var(--color-board-1);
  flex-shrink: 0;
}

.board-card--tone-2 .board-icon { background: var(--color-board-2); }
.board-card--tone-3 .board-icon { background: var(--color-board-3); }
.board-card--tone-4 .board-icon { background: var(--color-board-4); color: #FFFFFF; }
.board-card--tone-5 .board-icon { background: var(--color-board-5); color: var(--color-text-primary); }
.board-card--tone-6 .board-icon { background: var(--color-board-6); color: var(--color-text-primary); }

.board-info {
  display: grid;
  gap: 6px;
}

.board-name {
  margin: 0;
  font-size: 1rem;
  font-weight: 400;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.board-desc {
  margin: 0;
  font-size: 0.88rem;
  color: var(--color-text-secondary);
  line-height: 1.4;
}

.board-meta {
  display: flex;
  gap: 12px;
  font-size: 0.8rem;
  font-family: var(--font-mono);
  letter-spacing: 1px;
  color: var(--color-text-muted);
}
</style>
