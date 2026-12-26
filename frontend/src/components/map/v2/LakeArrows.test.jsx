import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import outlines from './areaOutlines.json'
import { layOutLake } from './geometry'
import LakeArrows from './LakeArrows'
import { SHOWN_AREAS, SHOWN_LAKE } from './shownLake'

const layout = layOutLake(outlines, SHOWN_LAKE, SHOWN_AREAS, true)
const region = (name, wind) => ({
  region: { id: name.toLowerCase().replaceAll(' ', '_'), name },
  wind: { from_direction: null, speed_knots: null, ...wind }
})
const render = (...dailyConditions) =>
  renderToStaticMarkup(
    <svg>
      <LakeArrows layout={layout} dailyConditions={dailyConditions} />
    </svg>
  )

describe('LakeArrows', () => {
  it("keeps the arrows to the lake's outline, islands left out", () => {
    const html = render(region('Western Lake Superior', { state: 'reported', from_direction: 'west', speed_knots: 20 }))

    expect(html).toContain('<clipPath id="lake-clip-v2"><path d="M')
    expect(html).toContain('clip-rule="evenodd"')
    expect(html).toContain('clip-path="url(#lake-clip-v2)"')
  })

  it("draws each Area's arrows, or says why it has none", () => {
    const html = render(
      region('Western Lake Superior', { state: 'reported', from_direction: 'west', speed_knots: 20 }),
      region('Eastern Lake Superior', { state: 'light' })
    )

    expect(html).toContain('wind-mask-v2-western_lake_superior')
    expect(html).toContain('20 kt')
    expect(html).toContain('Light wind')
    expect(html).not.toContain('wind-mask-v2-eastern_lake_superior')
  })

  it('labels a Peak wind under the Opening wind', () => {
    const peak = { from_direction: 'west', speed_knots: 45, when: 'this evening' }
    const html = render(
      region('Eastern Lake Superior', { state: 'reported', from_direction: 'west', speed_knots: 30, peak })
    )

    expect(html).toContain('30 kt')
    expect(html).toContain('45 kt this evening')
  })

  it('leaves out an Area the map has no outline for', () => {
    const html = render(region('Eastern Lake Erie', { state: 'reported', from_direction: 'west', speed_knots: 20 }))

    expect(html).not.toContain('<line')
    expect(html).not.toContain('20 kt')
  })

  it('draws nothing before the conditions load', () => {
    expect(render()).toBe('<svg></svg>')
  })
})
