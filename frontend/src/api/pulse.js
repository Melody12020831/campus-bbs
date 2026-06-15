import client from './client.js'

/** Fetch campus pulse data for word cloud. */
export function fetchPulse() {
  return client.get('/pulse/')
}
