<template>
  <div class="action-bar">
    <button
      type="button"
      class="action-button action-button--like"
      :class="{ active: liked, animating: likeAnimating }"
      :disabled="busyTarget === 'like'"
      @click="$emit('like')"
    >
      <svg class="action-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path v-if="liked" d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="currentColor" stroke="none" />
        <path v-else d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78z" />
      </svg>
      <span>赞 {{ likeCount }}</span>
    </button>

    <button
      type="button"
      class="action-button action-button--favorite"
      :class="{ active: favorited, animating: favoriteAnimating }"
      :disabled="busyTarget === 'favorite'"
      @click="$emit('favorite')"
    >
      <svg class="action-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <polygon v-if="favorited" points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" fill="currentColor" stroke="none" />
        <polygon v-else points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
      </svg>
      <span>{{ favorited ? '已收藏' : '收藏' }}</span>
    </button>

    <button
      type="button"
      class="action-button action-button--danger"
      :disabled="busyTarget === 'report'"
      @click="$emit('report')"
    >
      <svg class="action-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z" />
        <line x1="4" y1="22" x2="4" y2="15" />
      </svg>
      <span>举报</span>
    </button>
  </div>
</template>

/**
 * 帖子操作栏：点赞、收藏、分享
 */
<script setup>
defineProps({
  liked: {
    type: Boolean,
    default: false,
  },
  likeCount: {
    type: Number,
    default: 0,
  },
  favorited: {
    type: Boolean,
    default: false,
  },
  busyTarget: {
    type: String,
    default: '',
  },
  likeAnimating: {
    type: Boolean,
    default: false,
  },
  favoriteAnimating: {
    type: Boolean,
    default: false,
  },
})

defineEmits(['like', 'favorite', 'report'])
</script>

<style scoped>
.action-bar {
  border-top: 1px solid var(--color-border-light);
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-top: var(--space-10);
  padding-top: var(--space-4);
}

.action-icon {
  height: 16px;
  width: 16px;
  flex-shrink: 0;
}

.action-button {
  align-items: center;
  background: transparent;
  border: 0;
  border-radius: var(--radius-sm);
  color: var(--color-text-muted);
  cursor: pointer;
  display: inline-flex;
  font-size: var(--text-sm);
  gap: 6px;
  min-height: 32px;
  padding: 6px var(--space-3);
}

.action-button:hover {
  background: var(--color-border-light);
  color: var(--color-text-secondary);
}

.action-button--like.active {
  color: #F472B6;
}

.action-button--like:hover {
  color: #F472B6;
}

.action-button--favorite.active {
  color: #FBBF24;
}

.action-button--favorite:hover {
  color: #FBBF24;
}

.action-button.animating {
  animation: action-pop 360ms ease;
}

.action-button--danger:hover {
  background: var(--color-danger-light);
  color: var(--color-danger);
}

.action-button:disabled {
  cursor: wait;
  opacity: 0.65;
}

@keyframes action-pop {
  0% {
    transform: scale(1);
  }
  45% {
    transform: scale(1.12);
  }
  100% {
    transform: scale(1);
  }
}
</style>
