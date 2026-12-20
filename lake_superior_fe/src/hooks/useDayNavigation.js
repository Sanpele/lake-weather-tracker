import { useEffect, useEffectEvent } from 'react'
import { getPastWeather } from '../api/weatherApi'
import { neighbourDay, pastMoment } from '../utils/calendar'

const KEY_STEPS = { ArrowLeft: -1, ArrowRight: 1 }

/**
 * Moving to the day before or after, by function or with the arrow keys.
 * The days on either side are loaded in advance, so moving is instant.
 * @param {{date: ?string, today: string, earliestDate: ?string, pending: boolean, selectDay: function}} day
 * @returns {{previousDay: ?function, nextDay: ?function}} Null where there's no day to move to
 */
export function useDayNavigation({ date, today, earliestDate, pending, selectDay }) {
  const previous = neighbourDay(date, -1, today, earliestDate)
  const next = neighbourDay(date, 1, today, earliestDate)

  useEffect(() => {
    if (pending) return
    for (const day of [previous, next]) {
      // A failure here doesn't matter: the day is loaded again when it's picked
      if (day && day < today) getPastWeather(pastMoment(day, new Date())).catch(() => {})
    }
  }, [previous, next, today, pending])

  const onKeyDown = useEffectEvent((event) => {
    const step = KEY_STEPS[event.key]
    if (!step || event.defaultPrevented) return
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return
    // Arrow keys already mean something while typing, such as in the date box
    if (event.target.closest?.('input, textarea, select, [contenteditable]')) return
    const day = step < 0 ? previous : next
    if (!day) return
    event.preventDefault()
    // A held key waits for each day to appear, so it can't flood the backend
    if (event.repeat && pending) return
    selectDay(day)
  })

  useEffect(() => {
    const listener = (event) => onKeyDown(event)
    window.addEventListener('keydown', listener)
    return () => window.removeEventListener('keydown', listener)
  }, [])

  return {
    previousDay: previous && (() => selectDay(previous)),
    nextDay: next && (() => selectDay(next))
  }
}
