import { useCallback, useEffect, useRef, useState } from 'react'
import { pastDateFromUrl, pastMoment, urlForDate, winnipegDate } from '../utils/calendar'

// Browsers limit how often a page can change its URL, so wait for a pause between days
const URL_DELAY_MS = 250

function selectionFor(date) {
  const now = new Date()
  const today = winnipegDate(now)
  const pastDate = date && date < today ? date : null
  return { today, date: pastDate, at: pastDate && pastMoment(pastDate, now) }
}

function dateFromUrl() {
  return pastDateFromUrl(window.location.search, winnipegDate(new Date()))
}

/** Back returns to today, rather than through every day looked at. */
function writeDateToUrl(date) {
  const url = urlForDate(window.location.href, date)
  if (url === window.location.href) return
  if (dateFromUrl() === null) window.history.pushState(null, '', url)
  else window.history.replaceState(null, '', url)
}

/**
 * The selected day, kept in the page URL so a refresh or shared link opens it.
 * date and at are null for today, which shows current conditions.
 */
export function useSelectedDay() {
  const [selection, setSelection] = useState(() => selectionFor(dateFromUrl()))
  const urlTimer = useRef(null)

  useEffect(() => {
    const onPopState = () => {
      clearTimeout(urlTimer.current)
      setSelection(selectionFor(dateFromUrl()))
    }
    window.addEventListener('popstate', onPopState)
    return () => {
      window.removeEventListener('popstate', onPopState)
      clearTimeout(urlTimer.current)
    }
  }, [])

  const selectDay = useCallback((date) => {
    const next = selectionFor(date)
    setSelection(next)
    clearTimeout(urlTimer.current)
    urlTimer.current = setTimeout(() => writeDateToUrl(next.date), URL_DELAY_MS)
  }, [])

  return { ...selection, selectDay }
}
