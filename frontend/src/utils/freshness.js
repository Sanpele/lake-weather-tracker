import { formatMoment } from './calendar'

/**
 * Format a timestamp in the viewer's locale.
 * @param {string} iso - ISO 8601 time
 * @returns {string} Display text
 */
export function formatTime(iso) {
  return new Date(iso).toLocaleString()
}

/**
 * The warning to show when the backend says conditions are stale.
 * Staleness is decided on the server, so the viewer's clock never matters.
 * @param {{stale?: boolean, checked_at?: ?string}} data - /daily-conditions/ response
 * @param {(iso: string) => string} format - Formats the check time
 * @returns {?string} Warning text, or null when conditions are fresh
 */
export function staleNotice(data, format = formatTime) {
  if (data.stale !== true) return null
  const lastCheck = data.checked_at
    ? `The feed was last checked at ${format(data.checked_at)}.`
    : 'The feed has not been checked yet.'
  return `These conditions may be out of date. ${lastCheck}`
}

/**
 * What is uncertain about a past moment's conditions.
 * @param {{updated_at?: ?string, checked_at?: ?string, stale?: ?boolean}} data - /daily-conditions/?at= response
 * @param {(iso: string) => string} format - Formats the check time
 * @returns {?string} Notice text, or null when the conditions were fresh
 */
export function pastDayNotice(data, format = formatMoment) {
  if (!data.updated_at) return 'We have no forecast saved for this time.'
  if (!data.checked_at) return "We don't know whether this forecast was up to date at this time."
  if (!data.stale) return null
  return `This forecast may have been out of date by this time. The feed was last checked at ${format(data.checked_at)}.`
}
