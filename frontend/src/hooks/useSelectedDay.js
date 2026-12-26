import { useCallback, useEffect, useRef, useState } from 'react'
import {
  pastDateFromUrl,
  pastMoment,
  pastMomentFromUrl,
  urlForDate,
  urlForMoment,
  winnipegDate
} from '../utils/calendar'

// Browsers limit how often a page can change its URL, so wait for a pause between days
const URL_DELAY_MS = 250

function selectionFor(date) {
  const now = new Date()
  const today = winnipegDate(now)
  const pastDate = date && date < today ? date : null
  return { today, date: pastDate, at: pastDate && pastMoment(pastDate, now), exact: false }
}

function selectionForMoment(at) {
  return { today: winnipegDate(new Date()), date: winnipegDate(new Date(at)), at, exact: true }
}

function selectionFromUrl() {
  const { search } = window.location
  const now = new Date()
  const at = pastMomentFromUrl(search, now)
  return at ? selectionForMoment(at) : selectionFor(pastDateFromUrl(search, winnipegDate(now)))
}

/** Back returns to today, rather than through every day looked at. */
function writeSelectionToUrl({ date, at, exact }) {
  const { href } = window.location
  const url = exact ? urlForMoment(href, at) : urlForDate(href, date)
  if (url === href) return
  if (selectionFromUrl().at === null) window.history.pushState(null, '', url)
  else window.history.replaceState(null, '', url)
}

/**
 * The selected day or exact past moment, kept in the page URL so a refresh or
 * shared link opens it. at is null for today, which shows current conditions.
 * date is null for today too, unless an exact moment earlier today is selected.
 */
export function useSelectedDay() {
  const [selection, setSelection] = useState(selectionFromUrl)
  const urlTimer = useRef(null)

  useEffect(() => {
    const onPopState = () => {
      clearTimeout(urlTimer.current)
      setSelection(selectionFromUrl())
    }
    window.addEventListener('popstate', onPopState)
    return () => {
      window.removeEventListener('popstate', onPopState)
      clearTimeout(urlTimer.current)
    }
  }, [])

  const select = useCallback((next) => {
    setSelection(next)
    clearTimeout(urlTimer.current)
    urlTimer.current = setTimeout(() => writeSelectionToUrl(next), URL_DELAY_MS)
  }, [])
  const selectDay = useCallback((date) => select(selectionFor(date)), [select])
  const selectMoment = useCallback((at) => select(selectionForMoment(new Date(at).toISOString())), [select])

  const { today, date, at } = selection
  // A new selection of today is a new object, which tells useWeather to load it again
  return { today, date, at, selection, selectDay, selectMoment }
}
