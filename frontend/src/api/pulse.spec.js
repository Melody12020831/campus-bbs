import { describe, it, expect, vi, beforeEach } from 'vitest'

vi.mock('./client.js', () => ({
  default: { get: vi.fn() },
}))

describe('pulse API', () => {
  beforeEach(() => vi.clearAllMocks())

  it('calls GET /pulse/', async () => {
    const { default: client } = await import('./client.js')
    const mockWords = [{ word: '校园', weight: 10 }]
    client.get.mockResolvedValue(mockWords)

    const { fetchPulse } = await import('./pulse.js')
    const result = await fetchPulse()

    expect(client.get).toHaveBeenCalledWith('/pulse/')
    expect(result).toEqual(mockWords)
  })

  it('returns empty array when API returns empty', async () => {
    const { default: client } = await import('./client.js')
    client.get.mockResolvedValue([])

    const { fetchPulse } = await import('./pulse.js')
    const result = await fetchPulse()

    expect(result).toEqual([])
  })
})
