import { describePeak, getArrowColor, layOutArrows, windDrift } from '../../utils/windUtils'
import './WindArrow.css'

/**
 * Renders a grid of wind arrows filling a specific region, drifting the way the
 * wind blows and faster in stronger wind.
 * Arrows are kept to their area here, which fades into the next region's when it
 * has a fade, and to the lake. The label isn't, so the shore can't cut it off.
 * @param {string} lakeClip - The id of the lake's <clipPath>
 * @param {string} regionId - Keeps this region's mask ids apart from the others'
 * @param {object} bounds - The region's own part of the lake, where its label goes
 * @param {{x: number, y: number}} [label] - Where its label goes instead, if not mid-bounds
 * @param {object} area - Where its arrows go, from splitArrowAreas or getArrowArea
 * @param {?object} peak - The Peak wind, labelled under the Opening wind the arrows show
 */
function WindArrow({ lakeClip, regionId, bounds, label, area, fromDirection, windSpeed, peak }) {
  if (!bounds || !area) return null

  const color = getArrowColor(windSpeed)
  const drift = windDrift(fromDirection, windSpeed)
  const maskId = `wind-mask-${regionId}`
  const fadeId = `wind-fade-${regionId}`

  const labelX = label?.x ?? (bounds.minX + bounds.maxX) / 2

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
      <g clipPath={`url(#${lakeClip})`} mask={`url(#${maskId})`}>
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

      {/* Wind speed label, outlined so it reads over arrows of its own colour */}
      <text
        x={labelX}
        y={label?.y ?? (bounds.minY + bounds.maxY) / 2}
        fontSize="30"
        fill={color}
        textAnchor="middle"
        fontWeight="bold"
        stroke="#1f2937"
        strokeWidth="6"
        strokeLinejoin="round"
        paintOrder="stroke"
      >
        {windSpeed} kt
        {peak && (
          <tspan x={labelX} dy="26" fontSize="19" fill={getArrowColor(peak.speed_knots)}>
            {describePeak(peak)}
          </tspan>
        )}
      </text>
    </g>
  )
}

export default WindArrow
