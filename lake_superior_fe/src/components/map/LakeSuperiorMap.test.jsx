import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import LakeSuperiorMap from './LakeSuperiorMap'

const region = (id, wind) => ({ region: { id, name: id }, wind: { from_direction: null, speed_knots: null, ...wind } })
const render = (eastern, western) =>
  renderToStaticMarkup(
    <LakeSuperiorMap
      dailyConditions={[region('western_lake_superior', western), region('eastern_lake_superior', eastern)]}
    />
  )

describe('LakeSuperiorMap', () => {
  it('labels only the region without arrows', () => {
    const html = render({ state: 'light' }, { state: 'reported', from_direction: 'west', speed_knots: 20 })

    expect(html).toContain('Light wind')
    expect(html).toContain('too light to have a direction')
    expect(html).toContain('20 kt')
    expect(html.match(/<tspan/g)).toHaveLength(2)
  })

  it('tells variable wind apart from a missing forecast', () => {
    const html = render({ state: 'variable', speed_knots: 10 }, { state: 'unknown' })

    expect(html).toContain('Variable wind 10 kt')
    expect(html).toContain('Wind unknown')
  })

  it('has no labels before the conditions load', () => {
    expect(renderToStaticMarkup(<LakeSuperiorMap dailyConditions={undefined} />)).not.toContain('<text')
  })
})
