import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { InterestingWeatherLists } from './InterestingWeather'

const region = { id: 'eastern_lake_superior', name: 'Eastern Lake Superior' }
const render = (weather) =>
  renderToStaticMarkup(<InterestingWeatherLists weather={weather} onOpen={() => {}} />).replace(/\s/g, ' ')

describe('InterestingWeatherLists', () => {
  it('gives each entry its value, Area and moment', () => {
    const html = render({
      wind: [{ region, value: 45, when: 'this evening', at: '2026-02-27T23:31:00Z', current: false }],
      waves: [{ region, value: 5, when: '', at: '2026-03-16T15:47:00Z', current: false }]
    })

    expect(html).toContain('45 kt this evening')
    expect(html).toContain('Fri, Feb 27, 2026, 5:31 PM')
    expect(html).toContain('5 m')
    expect(html).toContain('Eastern Lake Superior')
  })

  it('marks a forecast that is still current, and an empty list', () => {
    const html = render({
      wind: [{ region, value: 40, when: '', at: '2026-12-23T23:31:00Z', current: true }],
      waves: []
    })

    expect(html).toContain('Current forecast')
    expect(html).toContain('None saved yet.')
  })
})
