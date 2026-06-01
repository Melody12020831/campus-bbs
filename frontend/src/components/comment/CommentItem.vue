<template>
  <article class="comment-item" :class="{ 'comment-item--nested': nested }">
    <div class="avatar" :class="{ 'avatar--anon': comment.is_anonymous }">
      {{ authorInitial }}
    </div>

    <div class="comment-main">
      <div class="comment-meta">
        <span class="comment-author">{{ authorName }}</span>
        <time class="comment-time">{{ formattedCreatedAt }}</time>
      </div>

      <blockquote v-if="comment.quote" class="comment-quote">
        {{ quoteAuthorName }}: {{ comment.quote.excerpt }}
      </blockquote>

      <p class="comment-body">{{ comment.body }}</p>

      <div class="comment-actions">
        <button
          type="button"
          class="inline-action"
          :class="{ active: comment.liked, animating: isCommentAnimating(comment.id) }"
          @click="$emit('like', comment)"
        >
          赞 {{ comment.like_count ?? 0 }}
        </button>
        <button type="button" class="reply-button" @click="$emit('reply', comment)">
          回复
        </button>
      </div>

      <div v-if="comment.replies?.length" class="nested-replies">
        <CommentItem
          v-for="reply in comment.replies"
          :key="reply.id"
          :comment="reply"
          :is-comment-animating="isCommentAnimating"
          nested
          @reply="$emit('reply', $event)"
          @like="$emit('like', $event)"
        />
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  comment: {
    type: Object,
    required: true,
  },
  nested: {
    type: Boolean,
    default: false,
  },
  isCommentAnimating: {
    type: Function,
    default: () => false,
  },
})

defineEmits(['reply', 'like'])

const authorName = computed(() => {
  if (props.comment.is_anonymous) return `匿名 #${props.comment.id}`
  return props.comment.author?.nickname || props.comment.author?.username || '未知用户'
})

const quoteAuthorName = computed(() => {
  if (!props.comment.quote) return ''
  if (props.comment.quote.is_anonymous) return `匿名 #${props.comment.quote.id}`
  return props.comment.quote.author?.nickname || props.comment.quote.author?.username || '未知用户'
})

const authorInitial = computed(() => {
  if (props.comment.is_anonymous) return '?'
  return authorName.value.trim().charAt(0).toUpperCase() || 'U'
})

const formattedCreatedAt = computed(() => {
  if (!props.comment.created_at) return '未知时间'
  const date = new Date(props.comment.created_at)
  if (Number.isNaN(date.getTime())) return props.comment.created_at
  return new Intl.DateTimeFormat('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
})

</script>

<style scoped>
.comment-item {
  display: flex;
  gap: var(--space-3);
  padding: var(--space-5) 0;
}

.comment-item + .comment-item {
  border-top: 1px solid var(--color-border-light);
}

.comment-item--nested {
  padding: var(--space-4) 0 0;
}

.comment-item--nested + .comment-item--nested {
  border-top: 0;
}

.avatar {
  align-items: center;
  background: var(--color-accent);
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  color: var(--color-bg);
  display: flex;
  flex: 0 0 auto;
  font-size: 11px;
  font-family: var(--font-mono);
  font-weight: 400;
  height: 26px;
  justify-content: center;
  width: 26px;
}

.comment-item--nested .avatar {
  font-size: 9px;
  height: 20px;
  width: 20px;
}

.avatar--anon {
  background: var(--color-border);
  color: var(--color-text-muted);
}

.comment-main {
  min-width: 0;
  width: 100%;
}

.comment-meta {
  align-items: baseline;
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
}

.comment-author {
  color: var(--color-text-primary);
  font-size: var(--text-sm);
  font-weight: 600;
}

.comment-time {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
}

.comment-quote {
  background: var(--color-border-light);
  border-left: 2px solid var(--color-divider);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  font-size: var(--text-sm);
  margin: 0 0 var(--space-3);
  padding: var(--space-2) var(--space-3);
}

.comment-body {
  color: var(--color-text-secondary);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  margin: 0;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}

.comment-actions {
  display: flex;
  gap: var(--space-3);
  margin-top: var(--space-3);
}

.inline-action {
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-size: var(--text-xs);
  padding: 0;
}

.inline-action.active,
.inline-action:hover {
  color: var(--color-accent);
}

.inline-action.animating {
  animation: inline-action-pop 360ms ease;
}

.reply-button {
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-size: var(--text-xs);
  padding: 0;
}

.reply-button:hover {
  color: var(--color-accent);
}

.nested-replies {
  border-left: 1px solid var(--color-border-light);
  margin-top: var(--space-3);
  padding-left: var(--space-4);
}

@keyframes inline-action-pop {
  0% {
    transform: scale(1);
  }
  45% {
    transform: scale(1.16);
  }
  100% {
    transform: scale(1);
  }
}
</style>
