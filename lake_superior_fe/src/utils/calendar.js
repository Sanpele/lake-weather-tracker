/** Calendar days use Winnipeg time, wherever the viewer is. */
const TIME_ZONE = 'America/Winnipeg'
const HALF_HOUR_MS = 30 * 60 * 1000

/**
 * The clock reading in Winnipeg at an instant, as if it were UTC.
 * @param {number} ms - Instant, in epoch milliseconds
 * @returns {number} The wall-clock time, in epoch milliseconds
 */
function winnipegClock(ms) {
  const parts = new Intl.DateTimeFormat('en-US', {
    timeZone: TIME_ZONE,
    hourCycle: 'h23',
    year: 'numeric',
    month: 'numeric',
    day: 'numeric',
    hour: 'numeric',
    minute: 'numeric'
  }).formatToParts(ms)
  const part = (type) => Number(parts.find((p) => p.type === type).value)
  return Date.UTC(part('year'), part('month') - 1, part('day'), part('hour'), part('minute'))
}

/**
 * @param {Date} now
 * @returns {string} The date in Winnipeg, as YYYY-MM-DD
 */
export function winnipegDate(now) {
  return new Date(winnipegClock(now.getTime())).toISOString().slice(0, 10)
}

/**
 * The moment to show for a past day: the same Winnipeg time of day as now,
 * rounded down to the half-hour so that lookups can share cached responses.
 * @param {string} date - YYYY-MM-DD
 * @param {Date} now
 * @returns {string} ISO 8601 time
 */
export function pastMoment(date, now) {
  const timeOfDay = winnipegClock(now.getTime()) % (24 * 60 * 60 * 1000)
  const wanted = Date.parse(`${date}T00:00:00Z`) + timeOfDay - (timeOfDay % HALF_HOUR_MS)
  // The offset on that date can differ from today's, so correct until the clock matches
  let moment = wanted
  for (let i = 0; i < 2; i += 1) moment += wanted - winnipegClock(moment)
  return new Date(moment).toISOString()
}

/**
 * The past day a page URL asks for.
 * @param {string} search - The URL's query string
 * @param {string} today - Today in Winnipeg, as YYYY-MM-DD
 * @returns {?string} YYYY-MM-DD, or null for today and anything unusable
 */
export function pastDateFromUrl(search, today) {
  const date = new URLSearchParams(search).get('date') ?? ''
  if (!/^[1-9]\d{3}-\d{2}-\d{2}$/.test(date)) return null
  const parsed = new Date(`${date}T00:00:00Z`)
  const isRealDate = !Number.isNaN(parsed.getTime()) && parsed.toISOString().startsWith(date)
  return isRealDate && date < today ? date : null
}

/**
 * @param {string} href - The page's URL
 * @param {?string} date - YYYY-MM-DD, or null for today
 * @returns {string} The URL that opens that day
 */
export function urlForDate(href, date) {
  const url = new URL(href)
  if (date) url.searchParams.set('date', date)
  else url.searchParams.delete('date')
  return url.toString()
}

/**
 * @param {string} iso - ISO 8601 time
 * @returns {string} For example "Thu, Dec 3, 2026, 3:00 PM"
 */
export function formatMoment(iso) {
  return new Date(iso).toLocaleString('en-US', {
    timeZone: TIME_ZONE,
    weekday: 'short',
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit'
  })
}
