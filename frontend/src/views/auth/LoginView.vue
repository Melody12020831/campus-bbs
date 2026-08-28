<template>
  <section class="auth-page">
    <div class="auth-spotlight auth-spotlight-left" />
    <div class="auth-spotlight auth-spotlight-right" />

    <div class="auth-grid">
      <aside class="auth-intro">
        <p class="auth-kicker">Campus BBS · 登录</p>
        <h1>在校园社区里，继续你的讨论。</h1>
        <p>
          发帖交流、关注好友、获取校园资讯，一切从登录开始。
        </p>
      </aside>

      <div class="auth-card">
        <div class="auth-card-header">
          <p class="auth-kicker">欢迎回来</p>
          <h2>登录你的账号</h2>
        </div>

        <form class="auth-form" @submit.prevent="handleSubmit">
          <label>
            <span>用户名</span>
            <input
              v-model.trim="form.username"
              type="text"
              autocomplete="username"
              placeholder="请输入用户名"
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

/**
 * 登录页面：学号/用户名 + 密码登录
 */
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
  username: '',
  password: '',
})

/** 提交登录表单，成功后跳转至 redirect 或首页 */
async function handleSubmit() {
  submitting.value = true
  errorMessage.value = ''
  appStore.showLoading()

  try {
    await userStore.login({
      username: form.username,
      password: form.password,
    })

    appStore.pushToast('登录成功', 'success')

    const redirectTo = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
    await router.replace(redirectTo || '/')
  } catch (error) {
    const message = error?.message || '登录失败，请检查用户名和密码。'
    errorMessage.value = message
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
