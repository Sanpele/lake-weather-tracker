import { Layer, Map, Source } from '@vis.gl/react-maplibre'
import { setWorkerUrl } from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'
import { useState } from 'react'
import outlines from './areaOutlines.json'
import { SHOWN_LAKE } from './shownLake'
import WindOverlay from './WindOverlay'

// MapLibre 6 finds its worker beside its own file, which bundling moves; this
// copies the worker into the build and points MapLibre at it
setWorkerUrl(workerUrl)

// OpenFreeMap: no key or account. Its tiles bring their own credits.
const STYLES = {
  light: {
    label: 'Light',
    url: 'https://tiles.openfreemap.org/styles/positron',
    areaColor: '#1e3a8a',
    labelColor: '#1e3a5f'
  },
  // Fiord is slate blue; OpenFreeMap's own "dark" is nearly black
  dark: {
    label: 'Dark',
    url: 'https://tiles.openfreemap.org/styles/fiord',
    areaColor: '#93c5fd',
    labelColor: '#dbeafe'
  }
}
const AREA_CREDIT = 'Area outlines: Environment and Climate Change Canada'

// West, south, east, north: the Great Lakes with a little room around them
const GREAT_LAKES = [-94.5, 40, -73.5, 51]
const AREAS = { type: 'FeatureCollection', features: outlines.features.filter((f) => f.properties.kind === 'area') }
const LAKE = outlines.features.find((f) => f.properties.kind === 'lake' && f.properties.name === SHOWN_LAKE)

function lakeBounds() {
  const points = LAKE.geometry.coordinates.flat()
  const lngs = points.map(([lng]) => lng)
  const lats = points.map(([, lat]) => lat)
  return [
    [Math.min(...lngs), Math.min(...lats)],
    [Math.max(...lngs), Math.max(...lats)]
  ]
}

// The Areas are clear until hovered or selected, so the arrows show through
const areaOpacity = (hovered, selected) => [
  'case',
  ['==', ['get', 'name'], selected ?? ''],
  0.25,
  ['==', ['get', 'name'], hovered ?? ''],
  0.12,
  0
]

/**
 * Map v2: the lake on an OpenFreeMap basemap, with each Area's outline to hover
 * and click, and today's wind arrows laid over the water.
 * @param {?string} selectedArea - The Area whose panel is picked out
 * @param {(area: ?string) => void} onSelectArea - Called with the clicked Area, or null
 */
function LakeMap({ dailyConditions, selectedArea, onSelectArea }) {
  const [style, setStyle] = useState('light')
  const [hovered, setHovered] = useState(null)
  const { url, areaColor, labelColor } = STYLES[style]

  // Dragging and tilting can't turn the map (props above); this stops a two-finger
  // twist and Shift+arrow keys too, since the arrows assume north is up
  const lockBearing = ({ target }) => {
    target.touchZoomRotate.disableRotation()
    target.keyboard.disableRotation()
  }

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', '--map-label-color': labelColor }}>
      <Map
        initialViewState={{ bounds: lakeBounds(), fitBoundsOptions: { padding: 16 } }}
        maxBounds={GREAT_LAKES}
        mapStyle={url}
        dragRotate={false}
        touchPitch={false}
        maxPitch={0}
        attributionControl={{ compact: true, customAttribution: AREA_CREDIT }}
        interactiveLayerIds={['area-fill']}
        cursor={hovered ? 'pointer' : 'grab'}
        onLoad={lockBearing}
        onMouseMove={(event) => setHovered(event.features?.[0]?.properties.name ?? null)}
        onMouseLeave={() => setHovered(null)}
        onClick={(event) => onSelectArea(event.features?.[0]?.properties.name ?? null)}
        style={{ width: '100%', height: '100%' }}
      >
        <Source id="areas" type="geojson" data={AREAS}>
          <Layer
            id="area-fill"
            type="fill"
            paint={{ 'fill-color': areaColor, 'fill-opacity': areaOpacity(hovered, selectedArea) }}
          />
          <Layer
            id="area-line"
            type="line"
            paint={{ 'line-color': areaColor, 'line-opacity': 0.5, 'line-width': 1 }}
          />
        </Source>
        <WindOverlay dailyConditions={dailyConditions} />
      </Map>
      <div role="group" aria-label="Map style" style={{ position: 'absolute', top: 8, left: 8, zIndex: 2, display: 'flex' }}>
        {Object.entries(STYLES).map(([key, { label }]) => (
          <button
            key={key}
            type="button"
            aria-pressed={style === key}
            onClick={() => setStyle(key)}
            style={{
              padding: '0.2rem 0.5rem',
              fontSize: '0.8rem',
              border: '1px solid #1e3a8a',
              background: style === key ? '#1e3a8a' : 'white',
              color: style === key ? 'white' : '#1e3a8a',
              cursor: 'pointer'
            }}
          >
            {label}
          </button>
        ))}
      </div>
    </div>
  )
}

export default LakeMap
