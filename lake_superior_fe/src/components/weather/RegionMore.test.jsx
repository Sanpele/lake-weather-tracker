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

  it('lists the outlook one day per line', () => {
    const html = render({
      forecast_text: null,
      wave_text: null,
      outlook: [
        { day: 'Sunday', text: '', steps: [{ when: '', state: 'reported', from_direction: 'northwest', speed_knots: 20 }] },
        { day: 'Monday', text: 'Winds unsettled.', steps: [] }
      ]
    })

    expect(html).toContain('Outlook')
    expect(html).toContain('<li>Sunday: northwest 20 kt</li>')
    expect(html).toContain('<li>Monday: Winds unsettled.</li>')
  })

  it('lists the timeline in order when something changes', () => {
    const html = render({
      forecast_text: null,
      wave_text: null,
      timeline: [
        { when: '', wind: { state: 'reported', from_direction: 'south', speed_knots: 15 }, waves: null },
        { when: 'near midnight', wind: { state: 'reported', from_direction: 'south', speed_knots: 25 }, waves: null }
      ]
    })

    expect(html).toContain('Timeline')
    expect(html).toContain('<li>At first: south 15 kt</li><li>Near midnight: south 25 kt</li>')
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
