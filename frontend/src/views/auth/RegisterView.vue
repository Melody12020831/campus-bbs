<template>
  <section class="auth-page auth-page-register">
    <div class="auth-spotlight auth-spotlight-left" />
    <div class="auth-spotlight auth-spotlight-right" />

    <div class="auth-grid register-grid">
      <aside class="auth-intro">
        <p class="auth-kicker">Campus BBS · 注册</p>
        <h1>加入校园论坛，开始你的发言。</h1>
        <p>
          填写学号、用户名、邮箱和院系信息后即可创建账号。
          注册完成后会自动登录并进入主页。
        </p>

        <p>填写学号等信息注册账号，注册后自动登录。</p>
      </aside>

      <div class="auth-card auth-card-large">
        <div class="auth-card-header">
          <p class="auth-kicker">创建新账号</p>
          <h2>注册校园论坛</h2>
        </div>

        <form class="auth-form register-form" @submit.prevent="handleSubmit">
          <div class="form-grid-2">
            <label>
              <span>学号</span>
              <input v-model.trim="form.student_id" type="text" autocomplete="username" required />
            </label>

            <label>
              <span>用户名</span>
              <input v-model.trim="form.username" type="text" autocomplete="nickname" required />
            </label>
          </div>

          <label>
            <span>邮箱</span>
            <input v-model.trim="form.email" type="email" autocomplete="email" required />
          </label>

          <div class="form-grid-2">
            <label>
              <span>院系</span>
              <input v-model.trim="form.department" type="text" placeholder="例如：计算机学院" />
            </label>

            <label>
              <span>入学年份</span>
              <input v-model.number="form.enrollment_year" type="number" min="1900" max="2100" />
            </label>
          </div>

          <div class="form-grid-2">
            <label>
              <span>密码</span>
              <input v-model="form.password" type="password" minlength="8" autocomplete="new-password" required />
            </label>

            <label>
              <span>确认密码</span>
              <input
                v-model="form.password_confirm"
                type="password"
                minlength="8"
                autocomplete="new-password"
                required
              />
            </label>
          </div>

          <p v-if="errorMessage" class="inline-error">{{ errorMessage }}</p>

          <button class="primary-button auth-submit" type="submit" :disabled="submitting">
            {{ submitting ? '注册中…' : '注册并登录' }}
          </button>
        </form>

        <div class="auth-footer">
          <span>已经有账号？</span>
          <RouterLink to="/login">去登录</RouterLink>
        </div>
      </div>
    </div>
  </section>
</template>

/**
 * 注册页面：填写学号、用户名、密码注册新账号
 */
<script setup>
import { onMounted, reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { useAppStore } from '../../stores/app'
import { useUserStore } from '../../stores/user'

const router = useRouter()
const userStore = useUserStore()
const appStore = useAppStore()

const submitting = ref(false)
const errorMessage = ref('')

const form = reactive({
  student_id: '',
  username: '',
  email: '',
  department: '',
  enrollment_year: null,
  password: '',
  password_confirm: '',
})

/** 提交注册表单，校验密码一致性后自动登录 */
async function handleSubmit() {
  submitting.value = true
  errorMessage.value = ''

  if (form.password !== form.password_confirm) {
    const message = '两次输入的密码不一致。'
    errorMessage.value = message
    appStore.pushToast(message, 'warning')
    submitting.value = false
    return
  }

  appStore.showLoading()

  try {
    await userStore.register({
      student_id: form.student_id,
      username: form.username,
      email: form.email,
      department: form.department,
      enrollment_year: form.enrollment_year || null,
      password: form.password,
      password_confirm: form.password_confirm,
    })

    localStorage.setItem('campus-bbs.tour-pending', 'true')
    appStore.pushToast('注册成功，已自动登录', 'success')

    await router.replace('/')
  } catch (error) {
    const message = error?.message || '注册失败，请检查输入内容。'
    errorMessage.value = message
    appStore.pushToast(message, 'error')
  } finally {
    appStore.hideLoading()
    submitting.value = false
  }
}

onMounted(() => {
  if (userStore.isLoggedIn) {
    router.replace('/')
  }
})
</script>
