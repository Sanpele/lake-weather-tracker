import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import PastDayBanner from './PastDayBanner'

const AT = '2026-12-03T20:00:00Z'
const render = (data) =>
  renderToStaticMarkup(<PastDayBanner at={AT} data={data} onBackToToday={() => {}} />).replace(/\s/g, ' ')

describe('PastDayBanner', () => {
  it('names the moment before its conditions have loaded', () => {
    const html = render(null)

    expect(html).toContain('Thu, Dec 3, 2026, 3:00 PM')
    expect(html).toContain('not today')
    expect(html).toContain('Back to today')
  })

  it("doesn't call a forecast from earlier today another day", () => {
    const now = new Date().toISOString()
    const html = renderToStaticMarkup(<PastDayBanner at={now} data={null} onBackToToday={() => {}} />)

    expect(html).toContain('since updated')
    expect(html).not.toContain('not today')
  })

  it('adds what is uncertain about the conditions', () => {
    const html = render({ at: AT, updated_at: AT, checked_at: null, stale: null })

    expect(html).toContain('We don&#x27;t know whether')
  })
})
