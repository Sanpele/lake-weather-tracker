import { describe, expect, it } from 'vitest'
import {
  formatMoment,
  neighbourDay,
  pastDateFromUrl,
  pastMoment,
  pastMomentFromUrl,
  urlForDate,
  urlForMoment,
  winnipegDate
} from './calendar'

describe('winnipegDate', () => {
  it('is the day in Winnipeg, not in UTC', () => {
    expect(winnipegDate(new Date('2026-12-04T04:59:00Z'))).toBe('2026-12-03')
    expect(winnipegDate(new Date('2026-12-04T05:00:00Z'))).toBe('2026-12-04')
  })
})

describe('pastMoment', () => {
  it('is the same time of day, rounded down to the half-hour', () => {
    // 4:59 PM in Winnipeg
    expect(pastMoment('2026-12-03', new Date('2026-12-19T21:59:40Z'))).toBe('2026-12-03T21:30:00.000Z')
  })

  it('keeps the time of day across a clock change', () => {
    // 3 PM was UTC-6 in January 2026, and UTC-5 in July
    expect(pastMoment('2026-01-15', new Date('2026-07-01T20:00:00Z'))).toBe('2026-01-15T21:00:00.000Z')
  })

  it('is right on the day the clocks change', () => {
    // 1 AM and 11 PM on March 8, when clocks went forward at 2 AM
    expect(pastMoment('2026-03-08', new Date('2026-12-19T06:00:00Z'))).toBe('2026-03-08T07:00:00.000Z')
    expect(pastMoment('2026-03-08', new Date('2026-12-20T04:00:00Z'))).toBe('2026-03-09T04:00:00.000Z')
  })

  it('stays on UTC-5 after Manitoba stopped changing clocks', () => {
    // 3 PM in July 2026, and 3 PM the winter after
    expect(pastMoment('2026-07-01', new Date('2026-12-19T20:00:00Z'))).toBe('2026-07-01T20:00:00.000Z')
    expect(pastMoment('2026-12-03', new Date('2027-07-01T20:00:00Z'))).toBe('2026-12-03T20:00:00.000Z')
  })

  it('stays on the picked day just after midnight', () => {
    expect(pastMoment('2026-12-03', new Date('2026-12-19T05:10:00Z'))).toBe('2026-12-03T05:00:00.000Z')
  })
})

describe('pastDateFromUrl', () => {
  it('reads a past date', () => {
    expect(pastDateFromUrl('?date=2026-12-03', '2026-12-19')).toBe('2026-12-03')
  })

  it.each(['', '?date=', '?date=2026-12-19', '?date=2026-12-20', '?date=2026-02-30', '?date=2026-13-01', '?date=soon', '?date=0001-01-01'])(
    'shows today for %j',
    (search) => {
      expect(pastDateFromUrl(search, '2026-12-19')).toBeNull()
    }
  )
})

describe('pastMomentFromUrl', () => {
  const NOW = new Date('2026-12-19T18:00:00Z')

  it('reads an exact past moment', () => {
    expect(pastMomentFromUrl('?at=2026-03-16T15:47:00Z', NOW)).toBe('2026-03-16T15:47:00.000Z')
  })

  it.each(['', '?at=', '?at=2026-12-19T18:00:00Z', '?at=2026-12-20T00:00:00Z', '?at=2026-13-01T00:00:00Z', '?at=2026-03-16', '?at=soon'])(
    'ignores %j',
    (search) => {
      expect(pastMomentFromUrl(search, NOW)).toBeNull()
    }
  )
})

describe('urlForMoment', () => {
  const AT = '2026-03-16T15:47:00.000Z'

  it('replaces a date, and is read back as the same moment', () => {
    const url = urlForMoment('https://x.test/?date=2026-12-03#map', AT)

    expect(new URL(url).searchParams.has('date')).toBe(false)
    expect(pastMomentFromUrl(new URL(url).search, new Date('2026-12-19T18:00:00Z'))).toBe(AT)
    expect(urlForDate(url, '2026-12-03')).toBe('https://x.test/?date=2026-12-03#map')
  })
})

describe('urlForDate', () => {
  it('adds and removes the date, keeping the rest of the URL', () => {
    expect(urlForDate('https://x.test/?a=1#map', '2026-12-03')).toBe('https://x.test/?a=1&date=2026-12-03#map')
    expect(urlForDate('https://x.test/?a=1&date=2026-12-03#map', null)).toBe('https://x.test/?a=1#map')
  })
})

describe('formatMoment', () => {
  it('gives the day and time in Winnipeg', () => {
    expect(formatMoment('2026-12-03T20:00:00Z').replace(/\s/g, ' ')).toBe('Thu, Dec 3, 2026, 3:00 PM')
  })
})

describe('neighbourDay', () => {
  const TODAY = '2026-12-19'
  const step = (date, by) => neighbourDay(date, by, TODAY, '2026-01-12')

  it('moves one day, across months too', () => {
    expect(step('2026-12-03', -1)).toBe('2026-12-02')
    expect(step('2026-11-30', 1)).toBe('2026-12-01')
    expect(step('2026-03-08', 1)).toBe('2026-03-09')
  })

  it('starts from today when no past day is shown', () => {
    expect(step(null, -1)).toBe('2026-12-18')
    expect(step('2026-12-18', 1)).toBe(TODAY)
  })

  it('stops at today and at the first saved day', () => {
    expect(step(null, 1)).toBeNull()
    expect(step('2026-01-12', -1)).toBeNull()
    expect(neighbourDay(null, -1, TODAY, null)).toBeNull()
  })
})
