/**
 * Wind utility functions for converting wind data to visual representations
 * Coordinates use the SVG's native viewBox (0-1024 x, 0-649 y)
 */

// Map full-word compass directions to degrees (0° = North, clockwise)
const DIRECTION_TO_DEGREES = {
  'north': 0,
  'northeast': 45,
  'east': 90,
  'southeast': 135,
  'south': 180,
  'southwest': 225,
  'west': 270,
  'northwest': 315
}

// The v1 map's lake, in its SVG's viewBox, split at x=590 to balance the visible
// lake area (the lake extends further east)
const V1_LAKE = { minX: 0, maxX: 1024, minY: 0, maxY: 649 }
const V1_SPLIT_X = 590
const V1_REGIONS = { western: 'western_lake_superior', eastern: 'eastern_lake_superior' }

/**
 * Convert wind direction string to degrees
 * @param {string} direction - Wind direction as full word (e.g., "north", "northeast")
 * @returns {number} Degrees (0-360), 0 = North
 */
export function directionToDegrees(direction) {
  if (!direction) return 0
  const normalized = direction.toLowerCase().trim()
  return DIRECTION_TO_DEGREES[normalized] ?? 0
}

/**
 * A marine wind is named for where it blows from, so its arrow points the opposite way
 * @param {string} fromDirection - Direction the wind blows from (e.g., "northwest")
 * @returns {number} Heading the arrow points toward (0-360), 0 = North
 */
export function windArrowHeading(fromDirection) {
  return (directionToDegrees(fromDirection) + 180) % 360
}

/**
 * Only a reported wind has a direction an arrow can honestly show
 * @param {{wind: {state: string}}} conditions - Daily conditions for a region
 * @returns {boolean} Whether to draw wind arrows
 */
export function hasWindArrows(conditions) {
  return conditions.wind.state === 'reported'
}

/**
 * Why a region has no wind arrows, to show on the map in their place
 * @param {{state: string, speed_knots: ?number}} wind
 * @returns {{title: string, detail: string}} Label text
 */
export function describeMissingArrows(wind) {
  switch (wind.state) {
    case 'light':
      return { title: 'Light wind', detail: 'too light to have a direction' }
    case 'variable':
      return { title: `Variable wind ${wind.speed_knots} kt`, detail: 'no steady direction' }
    default:
      return { title: 'Wind unknown', detail: 'no wind forecast to show' }
  }
}

/**
 * Describe a region's Opening wind, and its Peak wind when the backend sends one
 * (only when it's stronger), e.g. "southwest 15 kt, rising to 25 kt near noon".
 * @param {{state: string, from_direction: ?string, speed_knots: ?number, peak?: ?object}} wind
 * @returns {string} Display text
 */
export function describeWind(wind) {
  const opening = describeWindValue(wind)
  if (!wind.peak) return opening

  const { from_direction: direction } = wind.peak
  // The direction is only repeated when the wind turns
  const turned = direction && direction !== wind.from_direction ? `${direction} ` : ''
  return `${opening}, rising to ${turned}${describePeak(wind.peak)}`
}

/**
 * A Peak wind's speed and when it's due, e.g. "45 kt this evening"
 * @param {{speed_knots: number, when: string}} peak
 * @returns {string} Display text
 */
export function describePeak({ speed_knots: speed, when }) {
  return `${speed} kt${when ? ` ${when}` : ''}`
}

/**
 * Describe one wind value, such as an Opening wind or a Step
 * @param {{state: string, from_direction: ?string, speed_knots: ?number}} wind
 * @returns {string} e.g. "northwest 20 kt", "Light" or "Variable 10 kt"
 */
export function describeWindValue(wind) {

  switch (wind.state) {

    case 'reported':
      return `${wind.from_direction} ${wind.speed_knots} kt`
    case 'light':
      return 'Light'
    case 'variable':
      return `Variable ${wind.speed_knots} kt`
    default:
      return 'N/A'
  }
}

/**
 * Calculate individual arrow size based on wind speed
 * Stronger winds = larger arrows
 * @param {number|string} windSpeed - Wind speed in knots
 * @returns {number} Arrow size in SVG viewBox units
 */
export function getArrowSize(windSpeed) {
  const speed = parseFloat(windSpeed) || 0
  if (speed >= 30) return 126  // Large for gale force
  if (speed >= 20) return 90   // Medium for strong winds
  if (speed >= 10) return 72   // Small for moderate winds
  return 54                     // Smaller for light winds
}

/**
 * Get arrow color based on wind intensity
 * @param {number|string} windSpeed - Wind speed in knots
 * @returns {string} Hex color code
 */
export function getArrowColor(windSpeed) {
  const speed = parseFloat(windSpeed) || 0
  if (speed >= 30) return '#ef4444'  // Red - gale force
  if (speed >= 20) return '#f97316'  // Orange - strong winds
  if (speed >= 10) return '#fbbf24'  // Yellow - moderate winds
  return '#4ade80'                    // Green - light winds
}

/**
 * Get bounds for a region (area to fill with arrows)
 * @param {string} regionId - Region id from the daily conditions
 * @returns {{minX: number, maxX: number, minY: number, maxY: number}|undefined} Bounds in native SVG coordinates
 */
export function getRegionBounds(regionId) {
  const area = getArrowArea(regionId, false)
  if (!area) return undefined
  const { minX, maxX, minY, maxY } = area
  return { minX, maxX, minY, maxY }
}

// How far arrows drift each second, in SVG viewBox units, for each knot of wind
const DRIFT_PER_KNOT = 2
// The same at every wind speed, so arrow rows line up across regions
const GRID_SPACING = 100
// How far past the line between regions arrows reach when they fade into each other
const BLEND_REACH = 40

/**
 * Whether two regions' arrows look the same, so they can run together unblended
 * @param {object[]} dailyConditions - Daily conditions for every region
 * @returns {boolean}
 */
export function hasSameWind(dailyConditions) {
  const [first, ...others] = dailyConditions.map(({ wind }) => wind)
  return others.every(
    (wind) =>
      wind.state === first.state &&
      wind.from_direction === first.from_direction &&
      wind.speed_knots === first.speed_knots
  )
}

/**
 * The area a region's arrows cover, and where they fade out across the line
 * between regions
 * @param {string} regionId - Region id from the daily conditions
 * @param {boolean} blend - Whether to reach past the line and fade
 * @returns {{minX: number, maxX: number, minY: number, maxY: number, fade: ?{solidX: number, clearX: number}}}
 */
export function getArrowArea(regionId, blend) {
  const side = Object.keys(V1_REGIONS).find((key) => V1_REGIONS[key] === regionId)
  return side && splitArrowAreas(V1_LAKE, V1_SPLIT_X, blend)[side]
}

/**
 * A lake split at a line running north-south into western and eastern arrow
 * areas, which reach past the line and fade into each other when blend is set
 * @param {{minX: number, maxX: number, minY: number, maxY: number}} lake - Area to cover
 * @param {number} splitX - Where the western area ends and the eastern begins
 * @param {boolean} blend - Whether to reach past the line and fade
 * @returns {{western: object, eastern: object}} Each like getArrowArea's result
 */
export function splitArrowAreas(lake, splitX, blend) {
  const western = { ...lake, maxX: splitX, fade: null }
  const eastern = { ...lake, minX: splitX, fade: null }
  if (!blend) return { western, eastern }

  const west = splitX - BLEND_REACH
  const east = splitX + BLEND_REACH
  return {
    western: { ...western, maxX: east, fade: { solidX: west, clearX: east } },
    eastern: { ...eastern, minX: west, fade: { solidX: east, clearX: west } }
  }
}

/**
 * How the arrow grid moves: one grid step the way the wind blows, so it can loop.
 * @param {string} fromDirection - Direction the wind blows from
 * @param {number|string} windSpeed - Wind speed in knots
 * @returns {{x: number, y: number, seconds: number}} The step in SVG viewBox units
 *   and how long it takes, or 0 seconds when there's no speed to show
 */
export function windDrift(fromDirection, windSpeed) {
  const radians = (windArrowHeading(fromDirection) * Math.PI) / 180
  // Headings are multiples of 45°, so each axis moves a whole grid step or not at all
  const x = Math.round(Math.sin(radians)) * GRID_SPACING
  const y = Math.round(-Math.cos(radians)) * GRID_SPACING
  const speed = parseFloat(windSpeed) || 0
  const seconds = speed > 0 ? Math.hypot(x, y) / (speed * DRIFT_PER_KNOT) : 0
  return { x, y, seconds: Number(seconds.toFixed(2)) }
}

/**
 * Lay out an arrow grid, with the arrows that drift into it from outside
 * @param {{minX: number, maxX: number, minY: number, maxY: number}} bounds - Area to cover
 * @param {string} fromDirection - Direction the wind blows from
 * @param {number|string} windSpeed - Wind speed in knots
 * @returns {{line: {x1: number, y1: number, x2: number, y2: number}, arrowhead: string}[]}
 */
export function layOutArrows(bounds, fromDirection, windSpeed) {
  const radians = (windArrowHeading(fromDirection) * Math.PI) / 180
  const size = getArrowSize(windSpeed)
  const spacing = GRID_SPACING
  const drift = windDrift(fromDirection, windSpeed)

  const headSize = size * 0.3
  const headAngle = 30 * (Math.PI / 180)
  const margin = (Math.ceil(size / spacing) + 1) * spacing

  // Every region's grid starts from the same origin, so rows line up across regions
  const firstStep = (min) => Math.floor((min - margin) / spacing) * spacing

  const arrows = []
  for (let y = firstStep(bounds.minY); y <= bounds.maxY + margin; y += spacing) {
    for (let x = firstStep(bounds.minX); x <= bounds.maxX + margin; x += spacing) {
      const endX = x + size * Math.sin(radians)
      const endY = y - size * Math.cos(radians)

      // Skip arrows that stay outside the region for the whole loop
      const passesThrough =
        Math.max(x, endX + drift.x) + headSize >= bounds.minX &&
        Math.min(x, endX + drift.x) - headSize <= bounds.maxX &&
        Math.max(y, endY + drift.y) + headSize >= bounds.minY &&
        Math.min(y, endY + drift.y) - headSize <= bounds.maxY
      if (!passesThrough) continue

      const corner = (angle) =>
        `${endX - headSize * Math.sin(angle)},${endY + headSize * Math.cos(angle)}`
      arrows.push({
        line: { x1: x, y1: y, x2: endX, y2: endY },
        arrowhead: `${endX},${endY} ${corner(radians - headAngle)} ${corner(radians + headAngle)}`
      })
    }
  }
  return arrows
}
