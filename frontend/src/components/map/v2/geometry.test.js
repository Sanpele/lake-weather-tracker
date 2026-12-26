import { describe, expect, it } from 'vitest'
import outlines from './areaOutlines.json'
import { LAKE_WIDTH, layOutLake, mercator, overlayTransform } from './geometry'

const SUPERIOR_AREAS = { western: 'Western Lake Superior', eastern: 'Eastern Lake Superior' }
const layOut = (blend = false) => layOutLake(outlines, 'Lake Superior', SUPERIOR_AREAS, blend)

describe('layOutLake', () => {
  it('scales the lake to the v1 map width, keeping its shape', () => {
    const layout = layOut()

    expect(layout.width).toBe(LAKE_WIDTH)
    // Superior is about twice as wide as it is tall on a Mercator map
    expect(layout.height / layout.width).toBeGreaterThan(0.4)
    expect(layout.height / layout.width).toBeLessThan(0.6)
  })

  it('splits the lake between its Areas where they overlap', () => {
    const { [SUPERIOR_AREAS.western]: western, [SUPERIOR_AREAS.eastern]: eastern } = layOut().areas
    const westernShare = western.bounds.maxX / LAKE_WIDTH

    expect(western.bounds.maxX).toBe(eastern.bounds.minX)
    // The Areas meet a little east of the middle of the lake
    expect(westernShare).toBeGreaterThan(0.55)
    expect(westernShare).toBeLessThan(0.7)
  })

  it("labels the middle of each half of the whole lake, not of the Areas' shares", () => {
    const { areas, height } = layOut()
    const { [SUPERIOR_AREAS.western]: western, [SUPERIOR_AREAS.eastern]: eastern } = areas

    expect(western.label.x).toBe(LAKE_WIDTH / 4)
    expect(eastern.label.x).toBe((LAKE_WIDTH * 3) / 4)
    // The western half of Superior lies further south than the eastern half
    expect(western.label.y).toBeGreaterThan(height / 2)
    expect(western.label.y).toBeLessThan(height)
    expect(eastern.label.y).toBeGreaterThan(0)
    expect(eastern.label.y).toBeLessThan(western.label.y)
  })

  it('lets the arrows reach past the split and fade when blending', () => {
    const { [SUPERIOR_AREAS.western]: western, [SUPERIOR_AREAS.eastern]: eastern } = layOut(true).areas

    expect(western.area.maxX).toBeGreaterThan(western.bounds.maxX)
    expect(eastern.area.minX).toBeLessThan(eastern.bounds.minX)
    expect(western.area.fade).not.toBeNull()
  })

  it('draws the outline inside the lake box', () => {
    const { outlinePath, height } = layOut()
    const numbers = outlinePath.match(/-?\d+(\.\d+)?/g).map(Number)

    expect(outlinePath.startsWith('M')).toBe(true)
    expect(Math.min(...numbers)).toBeGreaterThanOrEqual(0)
    expect(Math.max(...numbers)).toBeLessThanOrEqual(Math.max(LAKE_WIDTH, height) + 0.1)
  })

  it('names a missing outline', () => {
    expect(() => layOutLake(outlines, 'Lake Erie', SUPERIOR_AREAS, false)).toThrow('No lake outline for Lake Erie')
  })
})

describe('overlayTransform', () => {
  it('pins the lake box to where the map projects its corners', () => {
    const layout = layOut()
    // A map showing the whole lake 512 pixels wide, its north-west corner at (100, 50)
    const [x0, y0] = mercator(layout.northWest)
    const [x1] = mercator(layout.southEast)
    const pixelsPerUnit = 512 / (x1 - x0)
    const project = (lngLat) => {
      const [x, y] = mercator(lngLat)
      return { x: 100 + (x - x0) * pixelsPerUnit, y: 50 + (y - y0) * pixelsPerUnit }
    }

    expect(overlayTransform(project, layout)).toBe('translate(100 50) scale(0.5)')
  })
})
