import { useMap } from '@vis.gl/react-maplibre'
import { useCallback, useMemo, useSyncExternalStore } from 'react'
import { hasSameWind } from '../../../utils/windUtils'
import outlines from './areaOutlines.json'
import { layOutLake, overlayTransform } from './geometry'
import LakeArrows from './LakeArrows'
import { SHOWN_AREAS, SHOWN_LAKE } from './shownLake'

/**
 * Today's SVG wind arrows, laid over the map and following it as it moves.
 * Only the transform changes as the map moves; the arrows themselves don't re-render.
 */
function WindOverlay({ dailyConditions }) {
  const map = useMap().current?.getMap()
  const blend = dailyConditions?.length ? !hasSameWind(dailyConditions) : false
  const layout = useMemo(() => layOutLake(outlines, SHOWN_LAKE, SHOWN_AREAS, blend), [blend])

  const subscribe = useCallback(
    (onChange) => {
      map?.on('move', onChange)
      map?.on('resize', onChange)
      return () => {
        map?.off('move', onChange)
        map?.off('resize', onChange)
      }
    },
    [map]
  )
  const transform = useSyncExternalStore(subscribe, () =>
    map ? overlayTransform((lngLat) => map.project(lngLat), layout) : null
  )
  const arrows = useMemo(
    () => <LakeArrows layout={layout} dailyConditions={dailyConditions} />,
    [layout, dailyConditions]
  )

  if (!transform) return null
  return (
    <svg
      aria-hidden="true"
      style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none', zIndex: 1 }}
    >
      <g transform={transform}>{arrows}</g>
    </svg>
  )
}

export default WindOverlay
