import client from './client.js'

export function fetchPulse() {
  return client.get('/pulse/')
}
