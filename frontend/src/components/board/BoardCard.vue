<template>
  <RouterLink class="board-card panel" :to="{ name: 'board', params: { slug: board.slug } }">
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

<script setup>
import { RouterLink } from 'vue-router'

defineProps({
  board: {
    type: Object,
    required: true,
  },
})
</script>

<style scoped>
.board-card {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 16px;
  padding: 20px;
  text-decoration: none;
  cursor: pointer;
}

.board-card:hover {
  transform: translateY(-2px);
}

.board-icon {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  font-weight: 800;
  font-size: 1.1rem;
  color: #ffffff;
  background: linear-gradient(135deg, var(--accent), var(--accent-strong));
  flex-shrink: 0;
}

.board-info {
  display: grid;
  gap: 6px;
}

.board-name {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
}

.board-desc {
  margin: 0;
  font-size: 0.88rem;
  color: var(--text-secondary);
  line-height: 1.4;
}

.board-meta {
  display: flex;
  gap: 12px;
  font-size: 0.8rem;
  color: var(--text-secondary);
}
</style>