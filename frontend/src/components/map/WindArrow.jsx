import { getArrowColor, layOutArrows, windDrift } from '../../utils/windUtils'
import './WindArrow.css'

/**
 * Renders a grid of wind arrows filling a specific region, drifting the way the
 * wind blows and faster in stronger wind.
 * Arrows are kept to their area here, which fades into the next region's when it
 * has a fade, and clipped to the lake by the parent's <clipPath>.
 * @param {string} regionId - Keeps this region's mask ids apart from the others'
 * @param {object} bounds - The region's own part of the lake, where its label goes
 * @param {{x: number, y: number}} [label] - Where its label goes instead, if not mid-bounds
 * @param {object} area - Where its arrows go, from splitArrowAreas or getArrowArea
 */
function WindArrow({ regionId, bounds, label, area, fromDirection, windSpeed }) {
  if (!bounds || !area) return null

  const color = getArrowColor(windSpeed)
  const drift = windDrift(fromDirection, windSpeed)
  const maskId = `wind-mask-${regionId}`
  const fadeId = `wind-fade-${regionId}`

  return (
    <g>
      {area.fade && (
        <linearGradient
          id={fadeId}
          gradientUnits="userSpaceOnUse"
          x1={area.fade.solidX}
          x2={area.fade.clearX}
          y1="0"
          y2="0"
        >
          <stop offset="0" stopColor="white" />
          <stop offset="1" stopColor="black" />
        </linearGradient>
      )}
      <mask
        id={maskId}
        maskUnits="userSpaceOnUse"
        x={area.minX}
        y={area.minY}
        width={area.maxX - area.minX}
        height={area.maxY - area.minY}
      >
        <rect
          x={area.minX}
          y={area.minY}
          width={area.maxX - area.minX}
          height={area.maxY - area.minY}
          fill={area.fade ? `url(#${fadeId})` : 'white'}
        />
      </mask>
      <g mask={`url(#${maskId})`}>
        <g
          className={drift.seconds ? 'wind-drift' : undefined}
          style={{
            '--drift-x': `${drift.x}px`,
            '--drift-y': `${drift.y}px`,
            '--drift-seconds': `${drift.seconds}s`
          }}
        >
          {layOutArrows(area, fromDirection, windSpeed).map(({ line, arrowhead }) => (
            <g key={`${line.x1},${line.y1}`}>
              <line {...line} stroke={color} strokeWidth="4" strokeLinecap="round" />
              <polygon points={arrowhead} fill={color} />
            </g>
          ))}
        </g>
      </g>

      {/* Wind speed label */}
      <text
        x={label?.x ?? (bounds.minX + bounds.maxX) / 2}
        y={label?.y ?? (bounds.minY + bounds.maxY) / 2}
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
