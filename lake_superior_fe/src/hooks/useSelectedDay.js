import { useCallback, useEffect, useState } from 'react'
import { pastDateFromUrl, pastMoment, urlForDate, winnipegDate } from '../utils/calendar'

function selectionFromUrl() {
  const now = new Date()
  const today = winnipegDate(now)
  const date = pastDateFromUrl(window.location.search, today)
  return { today, date, at: date && pastMoment(date, now) }
}

/**
 * The day on screen, kept in the page URL so a refresh or shared link opens it.
 * date and at are null for today, which shows current conditions.
 */
export function useSelectedDay() {
  const [selection, setSelection] = useState(selectionFromUrl)

  useEffect(() => {
    const onPopState = () => setSelection(selectionFromUrl())
    window.addEventListener('popstate', onPopState)
    return () => window.removeEventListener('popstate', onPopState)
  }, [])

  const selectDay = useCallback((date) => {
    const leavingToday = pastDateFromUrl(window.location.search, winnipegDate(new Date())) === null
    const url = urlForDate(window.location.href, date)
    // Back returns to today, rather than through every day looked at
    if (leavingToday) window.history.pushState(null, '', url)
    else window.history.replaceState(null, '', url)
    const next = selectionFromUrl()
    // Picking today leaves no date in the URL
    if (next.date === null) window.history.replaceState(null, '', urlForDate(window.location.href, null))
    setSelection(next)
  }, [])

  return { ...selection, selectDay }
}
