<template>
  <article class="comment-item" :class="{ 'comment-item--nested': nested }">
    <div class="avatar" :class="{ 'avatar--anon': comment.is_anonymous }">
      {{ authorInitial }}
    </div>

    <div class="comment-main">
      <div class="comment-meta">
        <RouterLink
          v-if="!comment.is_anonymous && comment.author?.id"
          class="comment-author comment-author--link"
          :to="{ name: 'user-profile', params: { id: comment.author.id } }"
        >
          {{ authorName }}
        </RouterLink>
        <span v-else class="comment-author">{{ authorName }}</span>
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
          <svg class="inline-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path v-if="comment.liked" d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="currentColor" stroke="none" />
            <path v-else d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78z" />
          </svg>
          赞 {{ comment.like_count ?? 0 }}
        </button>
        <button type="button" class="reply-button" @click="$emit('reply', comment)">
          回复
        </button>
        <button type="button" class="report-button" @click="$emit('report', comment)">
          举报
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
          @report="$emit('report', $event)"
        />
      </div>
    </div>
  </article>
</template>

/**
 * 单条评论展示组件：支持嵌套、匿名、点赞和删除
 */
<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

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

defineEmits(['reply', 'like', 'report'])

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
  color: #FFFFFF;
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
  font-weight: 400;
}

.comment-author--link {
  text-decoration: none;
  cursor: pointer;
}

.comment-author--link:hover {
  color: var(--color-accent);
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

.inline-icon {
  height: 14px;
  width: 14px;
  flex-shrink: 0;
  vertical-align: -2px;
}

.inline-action {
  align-items: center;
  display: inline-flex;
  gap: 3px;
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-size: var(--text-xs);
  padding: 0;
}

.inline-action.active,
.inline-action:hover {
  color: #F472B6;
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

.report-button {
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-size: var(--text-xs);
  margin-left: auto;
  padding: 0;
}

.report-button:hover {
  color: var(--color-danger);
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
