import axios from 'axios'

// 本地存储中 access token 和 refresh token 的键名
export const ACCESS_TOKEN_KEY = 'campus-bbs.access-token'
export const REFRESH_TOKEN_KEY = 'campus-bbs.refresh-token'

const client = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

const refreshClient = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

/**
 * 认证失败回调，用于路由跳转到登录页
 * refreshingPromise 用于防止并发刷新 token
 */
let authFailureHandler = null
let refreshingPromise = null

/** 设置认证失败时的回调处理器 */
export function setAuthFailureHandler(handler) {
  authFailureHandler = handler
}

/** 从 localStorage 中读取指定键名的 token */
function readToken(key) {
  try {
    return window.localStorage.getItem(key)
  } catch {
    return null
  }
}

/** 将 token 写入 localStorage，值为空时删除对应键 */
function writeToken(key, value) {
  try {
    if (value) {
      window.localStorage.setItem(key, value)
    } else {
      window.localStorage.removeItem(key)
    }
  } catch {
    // ignore
  }
}

/** 清除本地存储中的所有 token */
function clearTokens() {
  writeToken(ACCESS_TOKEN_KEY, '')
  writeToken(REFRESH_TOKEN_KEY, '')
}

/** 判断当前请求是否为登录/注册请求（不触发 token 刷新） */
function isLoginRequest(config) {
  const url = config?.url || ''
  return url.includes('/auth/login/') || url.includes('/auth/register/')
}

/** 判断当前请求是否为 token 刷新请求 */
function isRefreshRequest(config) {
  const url = config?.url || ''
  return url.includes('/auth/refresh/')
}

/**
 * 从后端响应体中提取可读错误信息
 * 按优先级：字段级错误 → non_field_errors → detail → message
 */
function extractErrorMessage(resp) {
  const body = resp?.data
  if (!body) {
    return null
  }

  const errorData = body.data && typeof body.data === 'object' ? body.data : body
  const firstField = Object.values(errorData)[0]
  if (Array.isArray(firstField) && typeof firstField[0] === 'string') {
    return firstField[0]
  }

  if (errorData.non_field_errors?.[0]) {
    return errorData.non_field_errors[0]
  }
  if (body.detail && typeof body.detail === 'string') {
    return body.detail
  }
  if (body.message && typeof body.message === 'string') {
    return body.message
  }
  return null
}

/** HTTP 状态码到中文错误消息的映射表 */
const HTTP_ERROR_MESSAGES = {
  400: '请求参数有误',
  401: '学号或密码错误',
  403: '权限不足',
  404: '请求的资源不存在',
  429: '请求过于频繁，请稍后再试',
  500: '服务器内部错误，请稍后再试',
}

/**
 * 使用 refresh token 获取新的 access token
 * 通过 refreshingPromise 防止并发刷新请求
 */
async function refreshAccessToken() {
  const refresh = getStoredRefreshToken()
  if (!refresh) {
    throw new Error('缺少刷新令牌')
  }

  if (!refreshingPromise) {
    refreshingPromise = refreshClient
      .post('/auth/refresh/', { refresh })
      .then((response) => {
        // refreshClient 无拦截器，需手动解包 { code, data } 格式
        const body = response.data
        const tokenData = (body && body.code === 0 && body.data) ? body.data : body
        const access = tokenData?.access
        const nextRefresh = tokenData?.refresh || refresh
        if (!access) {
          throw new Error('刷新令牌失败')
        }
        setStoredTokens({ access, refresh: nextRefresh })
        return access
      })
      .finally(() => {
        refreshingPromise = null
      })
  }

  return refreshingPromise
}

/**
 * 请求拦截器：自动为每个请求附加 Authorization header
 */
client.interceptors.request.use(
  (config) => {
    const token = readToken(ACCESS_TOKEN_KEY)
    if (token) {
      config.headers = config.headers || {}
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

/**
 * 响应拦截器：解包 { code, data } 格式，处理 401 自动刷新 token
 */
client.interceptors.response.use(
  (response) => {
    const payload = response.data
    if (payload && typeof payload === 'object' && 'code' in payload && 'data' in payload) {
      if (payload.code !== 0) {
        const err = new Error(extractErrorMessage(response) || payload.message || '请求失败')
        err.response = response
        throw err
      }
      return payload.data
    }
    return payload
  },
  async (error) => {
    const resp = error.response
    const originalRequest = error.config

    // 从响应体提取友好错误信息，包装成统一 Error
    function buildError() {
      const message =
        extractErrorMessage(resp) ||
        HTTP_ERROR_MESSAGES[resp?.status] ||
        error.message ||
        '网络错误，请稍后重试'
      const err = new Error(message)
      err.response = resp
      err.status = resp?.status
      return err
    }

    // 登录/注册请求失败，不触发 token 刷新，直接包装错误返回
    if (isLoginRequest(originalRequest)) {
      return Promise.reject(buildError())
    }

    if (resp?.status === 401 && originalRequest && !originalRequest._retry && !isRefreshRequest(originalRequest)) {
      originalRequest._retry = true

      try {
        const access = await refreshAccessToken()
        originalRequest.headers = originalRequest.headers || {}
        originalRequest.headers.Authorization = `Bearer ${access}`
        return client.request(originalRequest)
      } catch (refreshError) {
        clearTokens()
        if (authFailureHandler) {
          authFailureHandler()
        }
        return Promise.reject(refreshError)
      }
    }

    if (resp?.status === 401 && !isRefreshRequest(originalRequest)) {
      clearTokens()
      if (authFailureHandler) {
        authFailureHandler()
      }
    }

    return Promise.reject(buildError())
  },
)

/** 获取本地存储的 access token */
export function getStoredAccessToken() {
  return readToken(ACCESS_TOKEN_KEY)
}

/** 获取本地存储的 refresh token */
export function getStoredRefreshToken() {
  return readToken(REFRESH_TOKEN_KEY)
}

/** 将 access/refresh token 持久化到 localStorage */
export function setStoredTokens({ access, refresh }) {
  writeToken(ACCESS_TOKEN_KEY, access || '')
  writeToken(REFRESH_TOKEN_KEY, refresh || '')
}

/** 清除本地存储中的所有 token */
export function clearStoredTokens() {
  clearTokens()
}

export default client
