import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import RegionMore from './RegionMore'

const ISSUED = '2026-06-16T10:30:00-04:00'
const render = (conditions) => renderToStaticMarkup(<RegionMore conditions={conditions} />)

describe('RegionMore', () => {
  it('is collapsed by default and shows the forecast and wave text', () => {
    const html = render({
      forecast_text: { text: 'Wind southwest 15 knots.', issued_at: ISSUED },
      wave_text: { text: 'Waves 1 metre.', issued_at: ISSUED }
    })

    expect(html).toMatch(/^<details(?![^>]*\bopen\b)/)
    expect(html).toContain('Wind southwest 15 knots.')
    expect(html).toContain('Waves 1 metre.')
    expect(html).toContain('issued')
  })

  it('says when the feed has no forecast Bulletin', () => {
    expect(render({ forecast_text: null, wave_text: null })).toContain(
      'No forecast Bulletin in the latest feed.'
    )
  })

  it('renders nothing for an older backend without Bulletin text', () => {
    expect(render({})).toBe('')
  })
})
