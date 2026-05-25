import client from './client'

export function fetchLevel() {
  return client.get('/reputation/level/')
}

export function fetchHistory(params = {}) {
  return client.get('/reputation/history/', { params })
}
