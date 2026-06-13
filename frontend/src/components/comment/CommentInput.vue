<template>
  <section class="comment-input-section">
    <div v-if="replyTarget" class="reply-bar">
      <span>Replying to {{ replyTargetLabel }}</span>
      <button type="button" class="reply-dismiss" @click="$emit('cancel-reply')">
        Cancel
      </button>
    </div>

    <form class="comment-form" @submit.prevent="handleSubmit">
      <textarea
        :value="body"
        class="comment-textarea"
        rows="3"
        :placeholder="replyTarget ? 'Write a reply...' : 'Write a comment...'"
        :disabled="submitting"
        @input="handleBodyInput"
        @change="handleBodyInput"
        @compositionend="handleBodyInput"
      ></textarea>

      <div class="comment-form-footer">
        <label v-if="allowAnonymous" class="anonymous-toggle">
          <input v-model="isAnonymous" type="checkbox" :disabled="submitting" />
          <span>Anonymous</span>
        </label>
        <span v-else class="anonymous-hint">Anonymous comments are unavailable for this post.</span>

        <button
          type="submit"
          class="submit-button"
          :disabled="submitting || !canSubmit"
          :title="canSubmit ? '' : '请输入评论内容'"
        >
          {{ submitting ? 'Sending...' : 'Send' }}
        </button>
      </div>
    </form>

    <p v-if="error" class="input-error">{{ error }}</p>
  </section>
</template>

<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  submitting: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
  replyTarget: {
    type: Object,
    default: null,
  },
  allowAnonymous: {
    type: Boolean,
    default: false,
  },
  resetKey: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['submit', 'cancel-reply'])

const body = ref('')
const isAnonymous = ref(false)
const canSubmit = computed(() => body.value.trim().length > 0)

const replyTargetLabel = computed(() => {
  if (!props.replyTarget) return ''
  if (props.replyTarget.is_anonymous) return `Anonymous #${props.replyTarget.id}`
  return props.replyTarget.author?.nickname || props.replyTarget.author?.username || 'Unknown user'
})

watch(() => props.allowAnonymous, (allowed) => {
  if (!allowed) isAnonymous.value = false
})

watch(() => props.resetKey, () => {
  body.value = ''
  isAnonymous.value = false
})

function handleSubmit() {
  const trimmedBody = body.value.trim()
  if (!trimmedBody) return

  emit('submit', {
    body: trimmedBody,
    is_anonymous: props.allowAnonymous ? isAnonymous.value : false,
  })
}

function handleBodyInput(event) {
  body.value = event?.target?.value || ''
}
</script>

<style scoped>
.comment-input-section {
  background: var(--color-bg);
  border-top: 1px solid var(--color-divider);
  bottom: 0;
  margin-top: var(--space-8);
  padding: var(--space-4) 0 var(--space-2);
  position: sticky;
}

.reply-bar {
  align-items: center;
  background: var(--color-accent-light);
  border: 1px solid var(--color-border-light);
  border-bottom: 0;
  border-radius: var(--radius-md) var(--radius-md) 0 0;
  color: var(--color-accent);
  display: flex;
  font-size: var(--text-sm);
  justify-content: space-between;
  padding: var(--space-2) var(--space-3);
}

.reply-dismiss {
  background: transparent;
  border: 0;
  color: inherit;
  cursor: pointer;
  font-size: var(--text-sm);
  font-weight: 600;
}

.comment-form {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.reply-bar + .comment-form {
  border-top-left-radius: 0;
  border-top-right-radius: 0;
}

.comment-textarea {
  background: transparent;
  border: 0;
  color: var(--color-text-primary);
  display: block;
  line-height: var(--leading-normal);
  min-height: 92px;
  outline: none;
  padding: var(--space-4);
  resize: vertical;
  width: 100%;
}

.comment-textarea::placeholder {
  color: var(--color-text-muted);
}

.comment-form-footer {
  align-items: center;
  border-top: 1px solid var(--color-border-light);
  display: flex;
  gap: var(--space-3);
  justify-content: space-between;
  padding: var(--space-3) var(--space-4);
}

.anonymous-toggle {
  align-items: center;
  color: var(--color-text-secondary);
  display: inline-flex;
  font-size: var(--text-sm);
  gap: var(--space-2);
}

.anonymous-hint {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
}

.submit-button {
  background: var(--color-accent);
  border: 1px solid var(--color-accent);
  border-radius: var(--radius-full);
  color: var(--color-bg);
  cursor: pointer;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
  min-width: 76px;
  padding: 7px var(--space-4);
}

.submit-button:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.input-error {
  color: var(--color-danger);
  font-size: var(--text-sm);
  margin: var(--space-2) 0 0;
}

@media (max-width: 640px) {
  .comment-input-section {
    margin-left: calc(var(--space-4) * -1);
    margin-right: calc(var(--space-4) * -1);
    padding-left: var(--space-4);
    padding-right: var(--space-4);
  }

  .comment-form-footer {
    align-items: flex-start;
    flex-direction: column;
  }

  .submit-button {
    width: 100%;
  }
}
</style>
