import { API_BASE_URL } from '../constants/config'

/**
 * Fetch Daily conditions from the backend.
 * @param {?string} at - ISO time for Past conditions, or null for the current ones
 * @returns {Promise<object>} The /weather-report/ response
 */
export async function getWeather(at = null) {
  const query = at ? `?${new URLSearchParams({ at })}` : ''
  const res = await fetch(`${API_BASE_URL}weather-report/${query}`)
  if (!res.ok) throw new Error('Failed to fetch weather')
  const data = await res.json()
  // An older backend ignores at and sends current conditions, which must not pass as past ones
  if (at && !data.at) throw new Error('Past days are not available yet')
  return data
}
