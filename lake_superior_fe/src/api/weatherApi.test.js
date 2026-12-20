import { afterEach, describe, expect, it, vi } from 'vitest'
import { getPastWeather } from './weatherApi'

const respond = (body, ok = true) => vi.fn(async () => ({ ok, json: async () => body }))

describe('getPastWeather', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('fetches each moment once', async () => {
    const at = '2026-12-01T20:00:00.000Z'
    const fetch = respond({ at })
    vi.stubGlobal('fetch', fetch)

    await Promise.all([getPastWeather(at), getPastWeather(at)])
    await getPastWeather(at)

    expect(fetch).toHaveBeenCalledTimes(1)
  })

  it('tries again after a failure', async () => {
    const at = '2026-12-02T20:00:00.000Z'
    vi.stubGlobal('fetch', respond(null, false))
    await expect(getPastWeather(at)).rejects.toThrow('Failed to fetch weather')

    vi.stubGlobal('fetch', respond({ at }))
    await expect(getPastWeather(at)).resolves.toEqual({ at })
  })
})
