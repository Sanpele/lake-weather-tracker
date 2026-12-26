import { Component, lazy, Suspense, useState } from 'react'
import { supportsWebGL2 } from '../../utils/mapPage'
import LakeSuperiorMap from './LakeSuperiorMap'

// MapLibre is large, so it loads only once a page shows Map v2
const LakeMap = lazy(() => import('./v2/LakeMap'))

// Map v2 takes the same space as the v1 map, so nothing jumps when it loads
const FRAME = {
  width: '60vw',
  maxWidth: 1600,
  margin: '0.5rem 0 0.5rem calc(50% - 30vw)',
  aspectRatio: '1024 / 649',
  borderRadius: 8,
  overflow: 'hidden',
  background: '#F8FBFC'
}

/** Shows the v1 map instead of Map v2 if Map v2 fails to load or draw. */
class FallBackToV1 extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error) {
    console.error('Map v2 failed, showing the classic map', error)
  }

  render() {
    return this.state.failed ? this.props.fallback : this.props.children
  }
}

/**
 * Map v2, or the v1 map where the browser can't draw Map v2 (it needs WebGL2).
 */
function MapSection({ dailyConditions, selectedArea, onSelectArea }) {
  const [canDrawV2] = useState(supportsWebGL2)
  const classic = <LakeSuperiorMap dailyConditions={dailyConditions} />
  if (!canDrawV2) return classic

  return (
    <FallBackToV1 fallback={classic}>
      <div className="lake-map-v2" aria-label="Map of Lake Superior" style={FRAME}>
        <Suspense fallback={null}>
          <LakeMap dailyConditions={dailyConditions} selectedArea={selectedArea} onSelectArea={onSelectArea} />
        </Suspense>
      </div>
    </FallBackToV1>
  )
}

export default MapSection
