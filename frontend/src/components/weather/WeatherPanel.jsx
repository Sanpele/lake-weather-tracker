import { formatMoment } from '../../utils/calendar'
import { formatTime, staleNotice } from '../../utils/freshness'
import { describeVisibility, regionHazards } from '../../utils/hazards'
import { describeWarning, regionWarnings } from '../../utils/warnings'
import { describeWaveSteps } from '../../utils/waves'
import { regionCardId } from '../../utils/mapPage'
import { describeWind } from '../../utils/windUtils'
import RegionMore from './RegionMore'
import WaveLoader from './WaveLoader'

// A warning in effect stands out more than a watch
const WARNING_STYLES = {
  in_effect: { border: '1px solid #b91c1c', background: '#fee2e2', color: '#7f1d1d' },
  watch: { border: '1px solid #b45309', background: '#fef3c7', color: '#78350f' }
}

/**
 * A region's Marine warnings. The link opens Environment Canada's current
 * warnings, so it's left out on past days.
 */
function WarningList({ warnings, showLinks }) {
  if (warnings.length === 0) return null

  return (
    <ul aria-label="Marine warnings" style={{ listStyle: 'none', margin: '0 0 0.3rem 0', padding: 0 }}>
      {warnings.map((warning) => (
        <li
          key={`${warning.kind}-${warning.status}-${warning.whole_lake}`}
          style={{
            ...WARNING_STYLES[warning.status],
            margin: '0 0 0.2rem 0',
            padding: '0.25rem 0.4rem',
            borderRadius: 4,
            fontWeight: 600
          }}
        >
          {describeWarning(warning)}
          {showLinks && warning.link && (
            <>
              {' · '}
              <a href={warning.link} target="_blank" rel="noopener noreferrer" style={{ color: 'inherit' }}>
                Details
              </a>
            </>
          )}
        </li>
      ))}
    </ul>
  )
}

/**
 * How waves change through the forecast, under the Peak wave height. Nothing when they don't.
 */
function WaveTiming({ steps }) {
  const timing = describeWaveSteps(steps)
  if (!timing) return null
  return <p style={{ margin: '0 0 0.15rem 0', fontSize: '0.8rem' }}>{timing}</p>
}

/**
 * A region's weather and hazards, as the forecast words them.
 */

function HazardList({ hazards }) {
  if (hazards.length === 0) return null

  return (
    <div style={{ margin: '0.15rem 0' }}>
      <strong>Weather:</strong>
      <ul aria-label="Weather and hazards" style={{ listStyle: 'none', margin: 0, padding: 0 }}>
        {hazards.map((hazard) => (
          <li key={hazard.text}>{hazard.text}</li>
        ))}
      </ul>
    </div>
  )
}

/**
 * Displays Marine warnings, wind, waves, visibility, and weather from weather data.
 * The card of the Area clicked on the map, if any, is picked out.
 */

function WeatherPanel({ data, loading, error, selectedArea = null }) {
  if (loading) return <div className="weather-panel"><WaveLoader /></div>
  if (error) return <div className="weather-panel weather-panel--error">{error}</div>
  if (!data || !data.daily_conditions) return null

  // A past day's banner is in Winnipeg time and carries its own notice
  const format = data.at ? formatMoment : formatTime
  const notice = data.at ? null : staleNotice(data)

  return (
    <div className="weather-panel">
      <h3 style={{ margin: '0 0 0.5rem 0' }}>Daily Weather Reports</h3>
      {notice && (
        <p
          role="alert"
          style={{
            margin: '0 0 0.5rem 0',
            padding: '0.4rem',
            border: '1px solid #b45309',
            borderRadius: 4,
            background: '#fef3c7',
            color: '#78350f',
            fontSize: '0.85rem'
          }}
        >
          {notice}
        </p>
      )}
      <p style={{ margin: '0 0 0.5rem 0', fontSize: '0.8rem' }}>
        Updated: {data.updated_at ? format(data.updated_at) : 'N/A'}
        {' · '}
        Checked: {data.checked_at ? format(data.checked_at) : data.at ? 'unknown' : 'N/A'}
      </p>
      <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'center' }}>
        {data.daily_conditions.map((conditions) => (
          <div
            key={conditions.region.id}
            id={regionCardId(conditions.region.id)}
            aria-current={conditions.region.name === selectedArea || undefined}
            style={{
              flex: '0 1 280px',
              padding: '0.4rem',
              border: conditions.region.name === selectedArea ? '2px solid #1e3a8a' : '1px solid #ccc',
              borderRadius: 4,
              fontSize: '0.85rem'
            }}
          >
            <h4 style={{ margin: '0 0 0.3rem 0', fontSize: '0.95rem' }}>
              {conditions.region.name}
            </h4>
            <WarningList warnings={regionWarnings(conditions)} showLinks={!data.at} />

            <p style={{ margin: '0.15rem 0' }}><strong>Wind:</strong> {describeWind(conditions.wind)}</p>
            <p style={{ margin: '0.15rem 0' }}><strong>Wave Height:</strong> {conditions.peak_wave_height_m != null ? `${conditions.peak_wave_height_m} m` : 'N/A'}</p>
            <WaveTiming steps={conditions.wave_steps} />

            <p style={{ margin: '0.15rem 0' }}><strong>Visibility:</strong> {describeVisibility(conditions)}</p>
            <HazardList hazards={regionHazards(conditions)} />
            <RegionMore conditions={conditions} formatTime={format} />

          </div>
        ))}
      </div>
    </div>
  )
}

export default WeatherPanel
