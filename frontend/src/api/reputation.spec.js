// @vitest-environment jsdom

import { beforeEach, describe, expect, it, vi } from 'vitest'

import client from './client'
import { fetchHistory, fetchLevel } from './reputation'

vi.mock('./client', () => ({
  default: {
    get: vi.fn(),
  },
}))

beforeEach(() => {
  vi.clearAllMocks()
})

describe('reputation api', () => {
  it('fetchLevel calls GET /reputation/level/', async () => {
    const level = { level: 3, points: 120, next_level_points: 200 }
    client.get.mockResolvedValueOnce(level)

    const result = await fetchLevel()

    expect(client.get).toHaveBeenCalledWith('/reputation/level/')
    expect(result).toEqual(level)
  })

  it('fetchHistory passes query params', async () => {
    const history = { results: [], count: 0 }
    client.get.mockResolvedValueOnce(history)

    await fetchHistory({ page: 2 })

    expect(client.get).toHaveBeenCalledWith('/reputation/history/', {
      params: { page: 2 },
    })
  })

  it('fetchHistory defaults to empty params', async () => {
    client.get.mockResolvedValueOnce({ results: [] })

    await fetchHistory()

    expect(client.get).toHaveBeenCalledWith('/reputation/history/', {
      params: {},
    })
  })
})
