<template>
  <section class="comments-section">
    <div class="comments-header">
      <h2 class="comments-title">{{ totalCount }} 条评论</h2>
      <div class="sort-toggle" aria-label="评论排序">
        <button
          type="button"
          class="sort-button"
          :class="{ active: sortOrder === 'oldest' }"
          @click="$emit('sort-change', 'oldest')"
        >
          最早
        </button>
        <button
          type="button"
          class="sort-button"
          :class="{ active: sortOrder === 'newest' }"
          @click="$emit('sort-change', 'newest')"
        >
          最新
        </button>
      </div>
    </div>

    <div v-if="loading" class="comment-state">正在加载评论...</div>

    <div v-else-if="error" class="comment-state comment-state--error">
      <span>{{ error }}</span>
      <button type="button" class="state-button" @click="$emit('retry')">重试</button>
    </div>

    <div v-else-if="comments.length" class="comment-list">
      <CommentItem
        v-for="comment in comments"
        :key="comment.id"
        :comment="comment"
        :is-comment-animating="isCommentAnimating"
        @reply="$emit('reply', $event)"
        @like="$emit('like-comment', $event)"
        @report="$emit('report-comment', $event)"
      />
    </div>

    <div v-else class="comment-state">还没有评论，来说两句？</div>

    <div v-if="hasMore && !loading" class="pagination-row">
      <button type="button" class="load-more-button" @click="$emit('load-more')">
        加载更多
      </button>
    </div>
  </section>
</template>

/**
 * 评论列表组件：支持分页加载和排序切换
 */
<script setup>
import CommentItem from './CommentItem.vue'

defineProps({
  comments: {
    type: Array,
    default: () => [],
  },
  totalCount: {
    type: Number,
    default: 0,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
  hasMore: {
    type: Boolean,
    default: false,
  },
  sortOrder: {
    type: String,
    default: 'oldest',
  },
  isCommentAnimating: {
    type: Function,
    default: () => false,
  },
})

defineEmits(['load-more', 'retry', 'sort-change', 'reply', 'like-comment', 'report-comment'])
</script>

<style scoped>
.comments-section {
  border-top: 1px solid var(--color-divider);
  margin-top: var(--space-10);
  padding-top: var(--space-8);
}

.comments-header {
  align-items: center;
  display: flex;
  gap: var(--space-4);
  justify-content: space-between;
  margin-bottom: var(--space-3);
}

.comments-title {
  font-size: var(--text-lg);
  line-height: var(--leading-tight);
  margin: 0;
}

.sort-toggle {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  display: inline-flex;
  overflow: hidden;
}

.sort-button {
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-size: var(--text-sm);
  padding: 5px var(--space-3);
}

.sort-button + .sort-button {
  border-left: 1px solid var(--color-border);
}

.sort-button.active {
  background: var(--color-accent-light);
  color: var(--color-accent);
}

.comment-list {
  margin-top: var(--space-2);
}

.comment-state {
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  margin-top: var(--space-4);
  padding: var(--space-5);
}

.comment-state--error {
  align-items: center;
  background: var(--color-danger-light);
  color: var(--color-danger);
  display: flex;
  gap: var(--space-3);
  justify-content: space-between;
}

.state-button,
.load-more-button {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  cursor: pointer;
  font-size: var(--text-sm);
  padding: 6px var(--space-3);
}

.state-button:hover,
.load-more-button:hover {
  border-color: var(--color-text-muted);
  color: var(--color-text-primary);
}

.pagination-row {
  display: flex;
  justify-content: center;
  padding-top: var(--space-4);
}

@media (max-width: 640px) {
  .comments-header {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
