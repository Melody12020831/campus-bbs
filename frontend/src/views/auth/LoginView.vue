<template>
  <section class="auth-page">
    <div class="auth-spotlight auth-spotlight-left" />
    <div class="auth-spotlight auth-spotlight-right" />

    <div class="auth-grid">
      <aside class="auth-intro">
        <p class="auth-kicker">Campus BBS · 登录</p>
        <h1>在校园社区里，继续你的讨论。</h1>
        <p>
          占位文本
          占位文本
        </p>
      </aside>

      <div class="auth-card">
        <div class="auth-card-header">
          <p class="auth-kicker">欢迎回来</p>
          <h2>登录你的账号</h2>
        </div>

        <form class="auth-form" @submit.prevent="handleSubmit">
          <label>
            <span>学号</span>
            <input
              v-model.trim="form.studentId"
              type="text"
              autocomplete="username"
              placeholder="请输入学号"
              required
            />
          </label>

          <label>
            <span>密码</span>
            <input
              v-model="form.password"
              type="password"
              autocomplete="current-password"
              placeholder="请输入密码"
              minlength="8"
              required
            />
          </label>

          <p v-if="errorMessage" class="inline-error">{{ errorMessage }}</p>

          <button class="primary-button auth-submit" type="submit" :disabled="submitting">
            {{ submitting ? '登录中…' : '登录' }}
          </button>
        </form>

        <div class="auth-footer">
          <span>还没有账号？</span>
          <RouterLink to="/register">去注册</RouterLink>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { useAppStore } from '../../stores/app'
import { useUserStore } from '../../stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const appStore = useAppStore()

const submitting = ref(false)
const errorMessage = ref('')

const form = reactive({
  studentId: '',
  password: '',
})

async function handleSubmit() {
  submitting.value = true
  errorMessage.value = ''
  appStore.showLoading()

  try {
    await userStore.login({
      studentId: form.studentId,
      password: form.password,
    })

    appStore.pushToast('登录成功', 'success')

    const redirectTo = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
    await router.replace(redirectTo || '/')
  } catch (error) {
    const message = error?.message || '登录失败，请检查学号和密码。'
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
