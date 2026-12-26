/**
 * Places the wind arrows on Map v2.
 *
 * The arrows are drawn in the lake's own SVG coordinates: Web Mercator, scaled
 * so the lake is LAKE_WIDTH units wide, like the v1 map's viewBox. The arrow
 * sizes, spacing and drift speeds in windUtils then mean the same on both maps.
 * The map can't rotate or tilt, so following it is one translate and one scale.
 */
import { splitArrowAreas } from '../../../utils/windUtils'

export const LAKE_WIDTH = 1024

/** Web Mercator, as MapLibre uses it: 0 to 1 across the world, y down. */
export function mercator([lng, lat]) {
  const sin = Math.sin((lat * Math.PI) / 180)
  return [(lng + 180) / 360, 0.5 - Math.log((1 + sin) / (1 - sin)) / (4 * Math.PI)]
}

const rings = (geometry) =>
  geometry.type === 'Polygon' ? geometry.coordinates : geometry.coordinates.flat()

function extent(geometry) {
  const points = rings(geometry).flat()
  const lngs = points.map(([lng]) => lng)
  const lats = points.map(([, lat]) => lat)
  return {
    west: Math.min(...lngs),
    east: Math.max(...lngs),
    south: Math.min(...lats),
    north: Math.max(...lats)
  }
}

/** The point halfway between a lake's north and south shores at x. */
function midLake(lakeRings, x) {
  const shores = lakeRings.flatMap((ring) =>
    ring.slice(1).flatMap(([x2, y2], i) => {
      const [x1, y1] = ring[i]
      return x1 <= x !== x2 <= x ? [y1 + ((x - x1) / (x2 - x1)) * (y2 - y1)] : []
    })
  )
  return { x, y: (Math.min(...shores) + Math.max(...shores)) / 2 }
}

/**
 * Lay out one lake for the arrows: its outline as an SVG path and where each of
 * its Areas' arrows and labels go. For now a lake has a western and an eastern Area, as
 * Lake Superior does; the line between them is halfway across where they overlap.
 * @param {object} outlines - The FeatureCollection from build-area-outlines.mjs
 * @param {string} lakeName - e.g. "Lake Superior"
 * @param {{western: string, eastern: string}} areaNames - The lake's Areas
 * @param {boolean} blend - Whether the two Areas' arrows fade into each other
 */
export function layOutLake(outlines, lakeName, areaNames, blend) {
  const find = (kind, name) => {
    const feature = outlines.features.find((f) => f.properties.kind === kind && f.properties.name === name)
    if (!feature) throw new Error(`No ${kind} outline for ${name}`)
    return feature.geometry
  }
  const lake = find('lake', lakeName)
  const box = extent(lake)
  const [x0, y0] = mercator([box.west, box.north])
  const [x1, y1] = mercator([box.east, box.south])
  const scale = LAKE_WIDTH / (x1 - x0)
  const toLocal = (point) => {
    const [x, y] = mercator(point)
    return [(x - x0) * scale, (y - y0) * scale]
  }

  const height = (y1 - y0) * scale
  const splitLng = (extent(find('area', areaNames.western)).east + extent(find('area', areaNames.eastern)).west) / 2
  const split = (fade) =>
    splitArrowAreas({ minX: 0, maxX: LAKE_WIDTH, minY: 0, maxY: height }, toLocal([splitLng, box.north])[0], fade)
  // Each Area's own part of the lake, and where its arrows go, which reaches past it to blend
  const own = split(false)
  const arrows = split(blend)
  const bounds = ({ minX, maxX, minY, maxY }) => ({ minX, maxX, minY, maxY })
  const lakeRings = rings(lake).map((ring) => ring.map(toLocal))

  return {
    width: LAKE_WIDTH,
    height,
    // The corners the overlay is pinned to on the map
    northWest: [box.west, box.north],
    southEast: [box.east, box.south],
    outlinePath: lakeRings
      .map((ring) => `M${ring.map((point) => point.map((v) => v.toFixed(1)).join(' ')).join('L')}Z`)
      .join(''),
    // Labels sit mid-lake in each half of the whole lake: the Areas stop at the border, the arrows don't
    areas: {
      [areaNames.western]: {
        bounds: bounds(own.western),
        area: arrows.western,
        label: midLake(lakeRings, LAKE_WIDTH / 4)
      },
      [areaNames.eastern]: {
        bounds: bounds(own.eastern),
        area: arrows.eastern,
        label: midLake(lakeRings, (LAKE_WIDTH * 3) / 4)
      }
    }
  }
}

/**
 * The SVG transform that puts the lake's coordinates where the map shows it.
 * @param {(lngLat: number[]) => {x: number, y: number}} project - map.project
 */
export function overlayTransform(project, layout) {
  const northWest = project(layout.northWest)
  const southEast = project(layout.southEast)
  const scale = (southEast.x - northWest.x) / layout.width
  return `translate(${northWest.x} ${northWest.y}) scale(${scale})`
}
