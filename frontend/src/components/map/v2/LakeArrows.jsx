import { hasWindArrows } from '../../../utils/windUtils'
import MissingArrowsLabel from '../MissingArrowsLabel'
import WindArrow from '../WindArrow'

/**
 * The wind arrows and labels for one lake, in its layOutLake coordinates. The
 * arrows stay on the water: the whole lake's outline, past the Areas' own edges,
 * which stop at the border. Islands are holes in the outline.
 */
function LakeArrows({ layout, dailyConditions }) {
  if (!dailyConditions?.length) return null
  const placed = dailyConditions.filter((conditions) => layout.areas[conditions.region.name])

  return (
    <>
      <defs>
        <clipPath id="lake-clip-v2">
          <path d={layout.outlinePath} clipRule="evenodd" />
        </clipPath>
      </defs>
      <g clipPath="url(#lake-clip-v2)">
        {placed.filter(hasWindArrows).map((conditions) => (
          <WindArrow
            key={conditions.region.id}
            regionId={`v2-${conditions.region.id}`}
            {...layout.areas[conditions.region.name]}
            fromDirection={conditions.wind.from_direction}
            windSpeed={conditions.wind.speed_knots}
          />
        ))}
      </g>
      {placed
        .filter((conditions) => !hasWindArrows(conditions))
        .map((conditions) => (
          <MissingArrowsLabel
            key={conditions.region.id}
            bounds={layout.areas[conditions.region.name].bounds}
            label={layout.areas[conditions.region.name].label}
            wind={conditions.wind}
          />
        ))}
    </>
  )
}

export default LakeArrows
