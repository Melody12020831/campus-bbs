<template>
  <article class="notification-item" :class="{ 'is-unread': !notification.is_read }">
    <button class="notification-main" type="button" @click="handleOpen">
      <span class="type-badge" :data-type="notification.type">{{ typeLabel }}</span>
      <span class="notification-content">
        <strong>{{ titleText }}</strong>
        <span>{{ bodyText }}</span>
        <small>{{ createdTime }}</small>
      </span>
    </button>

    <button
      v-if="!notification.is_read"
      class="mark-read-button"
      type="button"
      :disabled="marking"
      @click="handleMarkRead"
    >
      {{ marking ? '处理中' : '标记已读' }}
    </button>
  </article>
</template>

/**
 * 单条通知展示组件：根据类型渲染图标和链接
 */
<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'

import { useAppStore } from '../../stores/app'
import { useInteractionStore } from '../../stores/interaction'

const props = defineProps({
  notification: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['opened', 'read'])

const router = useRouter()
const appStore = useAppStore()
const interactionStore = useInteractionStore()
const marking = ref(false)

const TYPE_LABELS = {
  like: '点赞',
  comment: '评论',
  reply: '回复',
  follow: '关注',
  favorite: '收藏',
  system: '系统',
}

const typeLabel = computed(() => TYPE_LABELS[props.notification.type] || '通知')

const titleText = computed(() => {
  if (props.notification.post_title) {
    return props.notification.post_title
  }
  if (props.notification.type === 'follow') {
    return '新的关注'
  }
  return '系统通知'
})

const bodyText = computed(() => {
  const senderName = props.notification.sender_name || '系统'
  const actionText = {
    like: '赞了你的内容',
    comment: '评论了你的帖子',
    reply: '回复了你的评论',
    follow: '关注了你',
    favorite: '收藏了你的帖子',
    system: '发送了一条系统通知',
  }[props.notification.type] || '与你产生了互动'

  return `${senderName} ${actionText}`
})

const createdTime = computed(() => {
  const value = props.notification.created_at
  if (!value) {
    return ''
  }
  return new Intl.DateTimeFormat('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value))
})

function getTargetRoute() {
  if (props.notification.post) {
    return {
      path: `/post/${props.notification.post}`,
      hash: props.notification.comment ? `#comment-${props.notification.comment}` : '',
    }
  }
  return { name: 'notifications' }
}

async function markReadIfNeeded() {
  if (props.notification.is_read) {
    return
  }
  await interactionStore.markRead(props.notification.id)
  emit('read', props.notification.id)
}

async function handleOpen() {
  try {
    await markReadIfNeeded()
    emit('opened', props.notification)
    router.push(getTargetRoute())
  } catch (error) {
    appStore.pushToast(error?.message || '打开通知失败', 'error')
  }
}

async function handleMarkRead() {
  marking.value = true
  try {
    await markReadIfNeeded()
    appStore.pushToast('通知已标记为已读', 'success')
  } catch (error) {
    appStore.pushToast(error?.message || '标记失败', 'error')
  } finally {
    marking.value = false
  }
}
</script>

<style scoped>
.notification-item {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
  padding: 14px;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  background: var(--surface-card);
}

.notification-item.is-unread {
  border-color: color-mix(in srgb, var(--color-accent), transparent 80%);
  background: color-mix(in srgb, var(--color-accent), transparent 96%);
}

.notification-main {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: 12px;
  align-items: start;
  width: 100%;
  border: 0;
  padding: 0;
  background: transparent;
  color: inherit;
  text-align: left;
}

.notification-content {
  display: grid;
  gap: 4px;
  min-width: 0;
}

.notification-content strong,
.notification-content span,
.notification-content small {
  overflow-wrap: anywhere;
}

.notification-content span,
.notification-content small {
  color: var(--text-secondary);
}

.type-badge {
  min-width: 44px;
  padding: 5px 8px;
  border: 1px solid currentColor;
  border-radius: var(--radius-full);
  color: #FFFFFF;
  background: var(--accent);
  font-size: 0.78rem;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
  text-align: center;
}

.type-badge[data-type='comment'],
.type-badge[data-type='reply'] {
  background: var(--success);
}

.type-badge[data-type='follow'],
.type-badge[data-type='favorite'] {
  background: var(--warning);
}

.type-badge[data-type='system'] {
  background: var(--color-divider);
  color: var(--color-text-primary);
}

.mark-read-button {
  min-height: 36px;
  padding: 0 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius-full);
  background: transparent;
  color: var(--accent);
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
}

.mark-read-button:disabled {
  opacity: 0.6;
}

@media (max-width: 640px) {
  .notification-item {
    grid-template-columns: 1fr;
  }

  .mark-read-button {
    justify-self: start;
  }
}
</style>
