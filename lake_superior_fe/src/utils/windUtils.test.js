import { describe, expect, it } from 'vitest'
import {
  describeWind,
  getRegionBounds,
  hasWindArrows,
  windArrowHeading
} from './windUtils'

describe('windArrowHeading', () => {
  it.each([
    ['north', 180],
    ['east', 270],
    ['south', 0],
    ['west', 90],
    ['northwest', 135],
    ['southeast', 315]
  ])('points a %s wind toward %i degrees', (fromDirection, heading) => {
    expect(windArrowHeading(fromDirection)).toBe(heading)
  })
})

describe('describeWind', () => {
  it.each([
    [{ state: 'reported', from_direction: 'northwest', speed_knots: 20 }, 'northwest 20 kt'],
    [{ state: 'light', from_direction: null, speed_knots: null }, 'Light'],
    [{ state: 'variable', from_direction: null, speed_knots: 10 }, 'Variable 10 kt'],
    [{ state: 'unknown', from_direction: null, speed_knots: null }, 'N/A']
  ])('describes %o as %s', (wind, text) => {
    expect(describeWind(wind)).toBe(text)
  })

  const southwest15 = { state: 'reported', from_direction: 'southwest', speed_knots: 15 }

  it('adds a rising Peak wind', () => {
    const peak = { from_direction: 'southwest', speed_knots: 25, when: 'near noon' }
    expect(describeWind({ ...southwest15, peak })).toBe('southwest 15 kt, rising to 25 kt near noon')
  })

  it('names the direction when the wind turns as it rises', () => {
    const peak = { from_direction: 'west', speed_knots: 25, when: 'this evening' }
    expect(describeWind({ ...southwest15, peak })).toBe(
      'southwest 15 kt, rising to west 25 kt this evening'
    )
  })

  it('rises from Light wind', () => {
    const wind = {
      state: 'light',
      from_direction: null,
      speed_knots: null,
      peak: { from_direction: 'northeast', speed_knots: 15, when: 'late overnight' }
    }
    expect(describeWind(wind)).toBe('Light, rising to northeast 15 kt late overnight')
  })

  it('says nothing more when there is no peak', () => {
    expect(describeWind({ ...southwest15, peak: null })).toBe('southwest 15 kt')
  })
})


describe('hasWindArrows', () => {
  it.each([
    ['reported', true],
    ['light', false],
    ['variable', false],
    ['unknown', false]
  ])('for %s wind is %s', (state, expected) => {
    expect(hasWindArrows({ wind: { state } })).toBe(expected)
  })
})

describe('getRegionBounds', () => {
  it('finds each region by its exact id', () => {
    expect(getRegionBounds('western_lake_superior')).toEqual({ minX: 0, maxX: 590, minY: 0, maxY: 649 })
    expect(getRegionBounds('eastern_lake_superior')).toEqual({ minX: 590, maxX: 1024, minY: 0, maxY: 649 })
  })

  it('has no bounds for an id it does not know', () => {
    expect(getRegionBounds('Eastern Lake Superior')).toBeUndefined()
  })
})
