import { describe, expect, it } from 'vitest'
import {
  describeWind,
  getArrowArea,
  getRegionBounds,
  hasSameWind,
  hasWindArrows,
  layOutArrows,
  windArrowHeading,
  windDrift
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

describe('windDrift', () => {
  it.each([
    ['north', 0, 1],
    ['northeast', -1, 1],
    ['east', -1, 0],
    ['southeast', -1, -1],
    ['south', 0, -1],
    ['southwest', 1, -1],
    ['west', 1, 0],
    ['northwest', 1, 1]
  ])('moves a %s wind one grid step the way it blows', (direction, x, y) => {
    const drift = windDrift(direction, 20)

    // Screen y grows downward, and adding 0 turns -0 into 0
    expect([drift.x + 0, drift.y + 0]).toEqual([x * 100, y * 100])
  })

  it('moves in proportion to the wind speed', () => {
    const speed = (direction, knots) => {
      const { x, y, seconds } = windDrift(direction, knots)
      return Math.hypot(x, y) / seconds
    }

    expect(speed('west', 40) / speed('west', 10)).toBeCloseTo(4, 1)
    expect(speed('northwest', 20)).toBeCloseTo(speed('west', 20), 0)
  })

  it('stays still with no speed', () => {
    expect(windDrift('west', 0).seconds).toBe(0)
  })
})

describe('layOutArrows', () => {
  const bounds = getRegionBounds('eastern_lake_superior')

  it.each(['north', 'northeast', 'east', 'southeast', 'south', 'southwest', 'west', 'northwest'])(
    'fills the region at the end of the loop just as at the start, in a %s wind',
    (direction) => {
      const drift = windDrift(direction, 30)
      const inside = ({ x, y }) =>
        x >= bounds.minX && x <= bounds.maxX && y >= bounds.minY && y <= bounds.maxY
      const tails = layOutArrows(bounds, direction, 30).map(({ line }) => ({ x: line.x1, y: line.y1 }))
      const key = ({ x, y }) => `${x},${y}`
      const start = tails.filter(inside).map(key).sort()
      const end = tails.map(({ x, y }) => ({ x: x + drift.x, y: y + drift.y })).filter(inside).map(key).sort()

      expect(start.length).toBeGreaterThan(20)
      expect(end).toEqual(start)
    }
  )
  it('lines up across regions with the same wind', () => {
    const nearMiddle = (regionId) =>
      layOutArrows(getRegionBounds(regionId), 'northwest', 30)
        .filter(({ line }) => line.x1 >= 500 && line.x1 <= 600)
        .map(({ line }) => `${line.x1},${line.y1}`)

    expect(nearMiddle('western_lake_superior').length).toBeGreaterThan(3)
    expect(nearMiddle('eastern_lake_superior')).toEqual(nearMiddle('western_lake_superior'))
  })
  it('keeps rows level across regions at different speeds', () => {
    const rows = (knots) => new Set(layOutArrows(bounds, 'west', knots).map(({ line }) => line.y1))

    expect([...rows(15)].filter((y) => y > 0 && y < 600)).toEqual([...rows(35)].filter((y) => y > 0 && y < 600))
  })
})

describe('getArrowArea', () => {
  it('overlaps the regions in the middle when they blend', () => {
    const west = getArrowArea('western_lake_superior', true)
    const east = getArrowArea('eastern_lake_superior', true)

    expect([east.minX, west.maxX]).toEqual([550, 630])
    // Each is solid where the other has faded out
    expect(west.fade).toEqual({ solidX: 550, clearX: 630 })
    expect(east.fade).toEqual({ solidX: 630, clearX: 550 })
  })

  it('meets at the line between regions otherwise', () => {
    expect(getArrowArea('western_lake_superior', false)).toMatchObject({ maxX: 590, fade: null })
    expect(getArrowArea('eastern_lake_superior', false)).toMatchObject({ minX: 590, fade: null })
  })
})

describe('hasSameWind', () => {
  const wind = (from_direction, speed_knots) => ({ wind: { state: 'reported', from_direction, speed_knots } })

  it('needs the same direction and speed', () => {
    expect(hasSameWind([wind('west', 20), wind('west', 20)])).toBe(true)
    expect(hasSameWind([wind('west', 15), wind('west', 20)])).toBe(false)
    expect(hasSameWind([wind('west', 20), wind('south', 20)])).toBe(false)
  })
})
