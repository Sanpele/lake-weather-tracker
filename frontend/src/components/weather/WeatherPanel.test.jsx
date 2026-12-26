import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import WeatherPanel from './WeatherPanel'

const TIME = '2026-12-03T20:00:00Z'
const LINK = 'https://www.weather.gc.ca/marine'
const render = (at, selectedArea) =>
  renderToStaticMarkup(
    <WeatherPanel
      loading={false}
      error={null}
      selectedArea={selectedArea}
      data={{
        at,
        updated_at: TIME,
        checked_at: TIME,
        stale: false,
        daily_conditions: [
          {
            region: { id: 'eastern_lake_superior', name: 'Eastern Lake Superior' },
            wind: { state: 'light', from_direction: null, speed_knots: null, peak: null },
            peak_wave_height_m: 1,
            visibility: null,
            warnings: [
              { kind: 'GALE_WARNING', name: 'Gale warning', status: 'in_effect', whole_lake: false, link: LINK }
            ]
          }
        ]
      }}
    />
  )

describe('WeatherPanel warnings', () => {
  it("links today's warnings to Environment Canada", () => {
    const html = render(null)

    expect(html).toContain('Gale warning')
    expect(html).toContain(`href="${LINK}"`)
  })

  it('shows past warnings without a link', () => {
    const html = render(TIME)

    expect(html).toContain('Gale warning')
    expect(html).not.toContain('href')
  })
})

describe('WeatherPanel selected Area', () => {
  it("picks out the card of the Area clicked on the map", () => {
    const html = render(null, 'Eastern Lake Superior')

    expect(html).toContain('id="region-eastern_lake_superior" aria-current="true"')
    expect(html).toContain('border:2px solid #1e3a8a')
  })

  it('picks out no card when no Area is selected', () => {
    const html = render(null, null)

    expect(html).not.toContain('aria-current')
    expect(html).not.toContain('2px solid')
  })
})
