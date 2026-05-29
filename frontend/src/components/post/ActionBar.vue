<template>
  <div class="action-bar">
    <button
      type="button"
      class="action-button"
      :class="{ active: liked, animating: likeAnimating }"
      :disabled="busyTarget === 'like'"
      @click="$emit('like')"
    >
      <span>{{ likeCount }} likes</span>
    </button>

    <button
      type="button"
      class="action-button"
      :class="{ active: favorited, animating: favoriteAnimating }"
      :disabled="busyTarget === 'favorite'"
      @click="$emit('favorite')"
    >
      <span>{{ favorited ? 'Favorited' : 'Favorite' }}</span>
    </button>

    <button
      type="button"
      class="action-button action-button--danger"
      :disabled="busyTarget === 'report'"
      @click="$emit('report')"
    >
      <span aria-hidden="true">!</span>
      <span>Report</span>
    </button>
  </div>
</template>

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

.action-button.active {
  color: var(--color-accent);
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
