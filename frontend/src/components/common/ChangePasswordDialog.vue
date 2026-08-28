<template>
  <div v-if="open" class="dialog-backdrop" @click.self="handleClose">
    <div class="dialog-card panel" role="dialog" aria-modal="true" aria-label="修改密码">
      <header class="dialog-header">
        <h3>修改密码</h3>
        <button type="button" class="icon-button ghost" @click="handleClose">×</button>
      </header>

      <form class="dialog-body" @submit.prevent="handleSubmit">
        <label>
          <span>旧密码</span>
          <input v-model="form.oldPassword" type="password" autocomplete="current-password" required />
        </label>

        <label>
          <span>新密码</span>
          <input v-model="form.newPassword" type="password" minlength="8" autocomplete="new-password" required />
        </label>

        <label>
          <span>确认新密码</span>
          <input v-model="form.confirmPassword" type="password" minlength="8" autocomplete="new-password" required />
        </label>

        <p v-if="errorMessage" class="inline-error">{{ errorMessage }}</p>

        <div class="dialog-actions">
          <button type="button" class="secondary-button" @click="handleClose">取消</button>
          <button class="primary-button" type="submit" :disabled="submitting">
            {{ submitting ? '提交中…' : '确认修改' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

/**
 * 修改密码弹窗组件
 */
<script setup>
import { reactive, ref, watch } from 'vue'
import { useAppStore } from '../../stores/app'
import { useUserStore } from '../../stores/user'

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['close'])

const appStore = useAppStore()
const userStore = useUserStore()

const submitting = ref(false)
const errorMessage = ref('')
const form = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

watch(
  () => props.open,
  (value) => {
    if (!value) {
      form.oldPassword = ''
      form.newPassword = ''
      form.confirmPassword = ''
      errorMessage.value = ''
      submitting.value = false
    }
  },
)

function handleClose() {
  if (submitting.value) {
    return
  }
  emit('close')
}

async function handleSubmit() {
  if (form.newPassword !== form.confirmPassword) {
    errorMessage.value = '两次输入的新密码不一致。'
    return
  }

  submitting.value = true
  errorMessage.value = ''
  appStore.showLoading()

  try {
    await userStore.changePassword({
      old_password: form.oldPassword,
      new_password: form.newPassword,
      new_password_confirm: form.confirmPassword,
    })
    appStore.pushToast('密码已更新', 'success')
    emit('close')
  } catch (error) {
    const message = error?.message || '修改密码失败，请稍后重试。'
    errorMessage.value = message
    appStore.pushToast(message, 'error')
  } finally {
    appStore.hideLoading()
    submitting.value = false
  }
}
</script>
