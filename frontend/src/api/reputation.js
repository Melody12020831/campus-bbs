import client from './client'

/** 获取当前用户的等级和声望信息 */
export function fetchLevel() {
  return client.get('/reputation/level/')
}

/** 获取声望变动历史记录，支持分页参数 */
export function fetchHistory(params = {}) {
  return client.get('/reputation/history/', { params })
}
