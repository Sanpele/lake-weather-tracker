import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import DayPicker from './DayPicker'

const render = (props) =>
  renderToStaticMarkup(<DayPicker date={null} today="2026-12-19" onSelect={() => {}} {...props} />)

describe('DayPicker', () => {
  it('allows the first saved day through today, starting on today', () => {
    const html = render({ earliestDate: '2026-01-04' })

    expect(html).toContain('min="2026-01-04"')
    expect(html).toContain('max="2026-12-19"')
    expect(html).toContain('value="2026-12-19"')
  })

  it('is hidden when the backend does not say which days it has', () => {
    expect(render({ earliestDate: null })).toBe('')
  })
})
