<template>
  <teleport to="body">
    <div v-if="open" class="dialog-backdrop" @click.self="$emit('close')">
      <form class="dialog" @submit.prevent="handleSubmit">
        <header class="dialog-header">
          <h2>Report content</h2>
          <button type="button" class="close-button" @click="$emit('close')">
            Close
          </button>
        </header>

        <div class="dialog-body">
          <div class="reason-grid">
            <button
              v-for="option in reasonOptions"
              :key="option"
              type="button"
              class="reason-chip"
              :class="{ selected: selectedReason === option }"
              @click="selectedReason = option"
            >
              {{ option }}
            </button>
          </div>

          <textarea
            v-model.trim="details"
            class="reason-textarea"
            rows="4"
            placeholder="Additional details"
            :disabled="submitting"
          ></textarea>

          <p v-if="error" class="dialog-error">{{ error }}</p>
        </div>

        <footer class="dialog-footer">
          <button type="button" class="secondary-button" @click="$emit('close')">
            Cancel
          </button>
          <button type="submit" class="danger-button" :disabled="submitting || !selectedReason">
            {{ submitting ? 'Submitting...' : 'Submit report' }}
          </button>
        </footer>
      </form>
    </div>
  </teleport>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
  submitting: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['close', 'submit'])

const reasonOptions = ['Spam', 'Harassment', 'Inappropriate', 'Plagiarism', 'Other']
const selectedReason = ref('')
const details = ref('')

watch(() => props.open, (open) => {
  if (!open) {
    selectedReason.value = ''
    details.value = ''
  }
})

function handleSubmit() {
  if (!selectedReason.value) return

  const reason = details.value
    ? `${selectedReason.value}: ${details.value}`
    : selectedReason.value

  emit('submit', reason)
}
</script>

<style scoped>
.dialog-backdrop {
  align-items: center;
  background: rgba(26, 26, 26, 0.24);
  display: flex;
  inset: 0;
  justify-content: center;
  padding: var(--space-4);
  position: fixed;
  z-index: 1000;
}

.dialog {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  color: var(--color-text-primary);
  max-width: 420px;
  overflow: hidden;
  width: 100%;
}

.dialog-header,
.dialog-footer {
  align-items: center;
  display: flex;
  justify-content: space-between;
  padding: var(--space-4);
}

.dialog-header {
  border-bottom: 1px solid var(--color-border-light);
}

.dialog-header h2 {
  font-size: var(--text-lg);
  margin: 0;
}

.close-button {
  background: transparent;
  border: 0;
  color: var(--color-text-muted);
  cursor: pointer;
  font-size: var(--text-sm);
  font-weight: 600;
}

.dialog-body {
  padding: var(--space-4);
}

.reason-grid {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
}

.reason-chip {
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  cursor: pointer;
  font-size: var(--text-sm);
  padding: 6px var(--space-3);
}

.reason-chip.selected {
  background: var(--color-danger-light);
  border-color: var(--color-danger);
  color: var(--color-danger);
}

.reason-textarea {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-primary);
  display: block;
  line-height: var(--leading-normal);
  padding: var(--space-3);
  resize: vertical;
  width: 100%;
}

.dialog-error {
  color: var(--color-danger);
  font-size: var(--text-sm);
  margin: var(--space-3) 0 0;
}

.dialog-footer {
  border-top: 1px solid var(--color-border-light);
  gap: var(--space-3);
}

.secondary-button,
.danger-button {
  border-radius: var(--radius-full);
  cursor: pointer;
  font-family: var(--font-mono);
  font-weight: 400;
  letter-spacing: 1px;
  padding: 7px var(--space-4);
}

.secondary-button {
  background: transparent;
  border: 1px solid var(--color-border);
  color: var(--color-text-secondary);
}

.danger-button {
  background: var(--color-danger);
  border: 1px solid var(--color-danger);
  color: var(--color-bg);
}

.danger-button:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}
</style>
