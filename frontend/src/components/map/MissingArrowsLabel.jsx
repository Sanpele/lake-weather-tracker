import { describeMissingArrows, describePeak } from '../../utils/windUtils'

/**
 * Says why a region has no wind arrows, so the empty water doesn't look broken,
 * and its Peak wind if it has one.
 * @param {object} bounds - The region's part of the lake, centred on
 * @param {{x: number, y: number}} [label] - Where to go instead, if not mid-bounds
 */
function MissingArrowsLabel({ bounds, label, wind }) {
  if (!bounds) return null

  const x = label?.x ?? (bounds.minX + bounds.maxX) / 2
  const y = label?.y ?? (bounds.minY + bounds.maxY) / 2
  const { title, detail } = describeMissingArrows(wind)

  return (
    <text x={x} y={y} fill="var(--map-label-color, #1e3a5f)" textAnchor="middle">
      <tspan x={x} fontSize="30" fontWeight="bold">{title}</tspan>
      <tspan x={x} dy="26" fontSize="19">{detail}</tspan>
      {wind.peak && (
        <tspan x={x} dy="24" fontSize="19" fontWeight="bold">{describePeak(wind.peak)}</tspan>
      )}
    </text>
  )
}

export default MissingArrowsLabel
