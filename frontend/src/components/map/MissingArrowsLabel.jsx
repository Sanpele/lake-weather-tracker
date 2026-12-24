import { describeMissingArrows } from '../../utils/windUtils'

/**
 * Says why a region has no wind arrows, so the empty water doesn't look broken.
 * @param {object} bounds - The region's part of the lake, centred on
 */
function MissingArrowsLabel({ bounds, wind }) {
  if (!bounds) return null

  const x = (bounds.minX + bounds.maxX) / 2
  const y = (bounds.minY + bounds.maxY) / 2
  const { title, detail } = describeMissingArrows(wind)

  return (
    <text x={x} y={y} fill="#1e3a5f" textAnchor="middle">
      <tspan x={x} fontSize="30" fontWeight="bold">{title}</tspan>
      <tspan x={x} dy="26" fontSize="19">{detail}</tspan>
    </text>
  )
}

export default MissingArrowsLabel
