import {
  getArrowColor,
  getRegionBounds,
  layOutArrows,
  windDrift
} from '../../utils/windUtils'
import './WindArrow.css'

/**
 * Renders a grid of wind arrows filling a specific region, drifting the way the
 * wind blows and faster in stronger wind.
 * Arrows are clipped to their region here, and to the lake by the parent's <clipPath>.
 */
function WindArrow({ regionId, fromDirection, windSpeed }) {
  const bounds = getRegionBounds(regionId)
  if (!bounds) return null

  const color = getArrowColor(windSpeed)
  const drift = windDrift(fromDirection, windSpeed)
  const clipId = `wind-clip-${regionId}`

  return (
    <g>
      <clipPath id={clipId}>
        <rect
          x={bounds.minX}
          y={bounds.minY}
          width={bounds.maxX - bounds.minX}
          height={bounds.maxY - bounds.minY}
        />
      </clipPath>
      <g clipPath={`url(#${clipId})`}>
        <g
          className={drift.seconds ? 'wind-drift' : undefined}
          style={{
            '--drift-x': `${drift.x}px`,
            '--drift-y': `${drift.y}px`,
            '--drift-seconds': `${drift.seconds}s`
          }}
        >
          {layOutArrows(bounds, fromDirection, windSpeed).map(({ line, arrowhead }) => (
            <g key={`${line.x1},${line.y1}`}>
              <line {...line} stroke={color} strokeWidth="4" strokeLinecap="round" />
              <polygon points={arrowhead} fill={color} />
            </g>
          ))}
        </g>
      </g>

      {/* Wind speed label at center of region */}
      <text
        x={(bounds.minX + bounds.maxX) / 2}
        y={(bounds.minY + bounds.maxY) / 2}
        fontSize="30"
        fill={color}
        textAnchor="middle"
        fontWeight="bold"
        style={{ textShadow: '0 0 3px rgba(0,0,0,0.8)' }}
      >
        {windSpeed} kt
      </text>
    </g>
  )
}

export default WindArrow
