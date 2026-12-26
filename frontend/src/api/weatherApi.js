import { apiUrl } from '../constants/config'

/**
 * Fetch Daily conditions from the backend.
 * @param {?string} at - ISO time for Past conditions, or null for the current ones
 * @returns {Promise<object>} The /daily-conditions/ response
 */
export async function getWeather(at = null) {
  const query = at ? `?${new URLSearchParams({ at })}` : ''
  const res = await fetch(apiUrl(`daily-conditions/${query}`))
  if (!res.ok) throw new Error('Failed to fetch weather')
  const data = await res.json()
  // An older backend ignores at and sends current conditions, which must not pass as past ones
  if (at && !data.at) throw new Error('Past days are not available yet')
  return data
}

/**
 * Fetch the forecasts worth looking back at.
 * @returns {Promise<{wind: object[], waves: object[]}>} The /interesting-weather/ response
 */
export async function getInterestingWeather() {
  const res = await fetch(apiUrl('interesting-weather/'))
  if (!res.ok) throw new Error('Failed to load interesting weather')
  return res.json()
}

// Past conditions don't change, so each moment is only fetched once per visit
const pastWeather = new Map()

/**
 * Past conditions, from memory when they've been loaded before. Also used to
 * load a day in advance.
 * @param {string} at - ISO time
 * @returns {Promise<object>} The /daily-conditions/ response
 */
export function getPastWeather(at) {
  if (!pastWeather.has(at)) {
    const loading = getWeather(at)
    pastWeather.set(at, loading)
    // A failed load can be tried again
    loading.catch(() => pastWeather.delete(at))
  }
  return pastWeather.get(at)
}
