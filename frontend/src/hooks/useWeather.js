import { useState, useEffect } from 'react'
import { getPastWeather, getWeather } from '../api/weatherApi'

// How long the old day stays on screen before the loading animation replaces it
const SLOW_MS = 400

/**
 * Hook to load and expose weather data (wind, waves, visibility).
 * While a new moment loads, everything returned still describes the old one, so
 * the page swaps all at once and can't mislabel a day. shownAt says which it is.
 * @param {?string} at - ISO time for Past conditions, or null for the current ones
 * @param {object} selection - Loads again when this changes, so picking today refreshes it
 */
export function useWeather(at, selection) {
  const [result, setResult] = useState(null)
  const [slowAt, setSlowAt] = useState(undefined)
  const [earliestDate, setEarliestDate] = useState(null)

  useEffect(() => {
    let cancelled = false
    const slow = setTimeout(() => setSlowAt(at), SLOW_MS)
    const finish = (next) => {
      clearTimeout(slow)
      if (cancelled) return
      setSlowAt(undefined)
      setResult({ at, ...next })
    }
    const request = at ? getPastWeather(at) : getWeather()
    request
      .then((data) => {
        finish({ data, error: null })
        if (!cancelled) setEarliestDate(data.earliest_date ?? null)
      })
      .catch((e) => finish({ data: null, error: e?.message ?? 'Failed to load weather' }))
    return () => {
      cancelled = true
      clearTimeout(slow)
    }
  }, [at, selection])

  const pending = result?.at !== at
  if (result === null || (pending && slowAt === at)) {
    return { shownAt: at, data: null, error: null, loading: true, pending: true, earliestDate }
  }
  return {
    shownAt: result.at,
    data: result.data,
    error: result.error,
    loading: false,
    pending,
    earliestDate
  }
}
