import { useState, useEffect } from 'react'
import { getWeather } from '../api/weatherApi'

/**
 * Hook to load and expose weather data (wind, waves, visibility).
 * Data for another moment is never returned, so the page can't mislabel it.
 * @param {?string} at - ISO time for Past conditions, or null for the current ones
 */
export function useWeather(at = null) {
  const [result, setResult] = useState(null)
  const [earliestDate, setEarliestDate] = useState(null)

  useEffect(() => {
    let cancelled = false
    getWeather(at)
      .then((data) => {
        if (cancelled) return
        setResult({ at, data, error: null })
        setEarliestDate(data.earliest_date ?? null)
      })
      .catch((e) => {
        if (!cancelled) setResult({ at, data: null, error: e?.message ?? 'Failed to load weather' })
      })
    return () => { cancelled = true }
  }, [at])

  const loaded = result?.at === at ? result : null
  return {
    data: loaded?.data ?? null,
    loading: loaded === null,
    error: loaded?.error ?? null,
    earliestDate
  }
}
