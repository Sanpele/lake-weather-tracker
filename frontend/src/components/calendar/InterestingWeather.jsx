import { useState } from 'react'
import { getInterestingWeather } from '../../api/weatherApi'
import { formatMoment } from '../../utils/calendar'
import { describePeak } from '../../utils/windUtils'

const LISTS = [
  {
    name: 'wind',
    title: 'Strongest forecast wind',
    describe: ({ value, when }) => describePeak({ speed_knots: value, when })
  },
  { name: 'waves', title: 'Highest forecast waves', describe: ({ value }) => `${value} m` }
]

/**
 * The two lists, each entry a button that opens the moment its forecast was showing.
 * @param {{wind: object[], waves: object[]}} weather - The /interesting-weather/ response
 */
export function InterestingWeatherLists({ weather, onOpen }) {
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0 2rem', justifyContent: 'center', textAlign: 'left' }}>
      {LISTS.map(({ name, title, describe }) => (
        <section key={name}>
          <h2 style={{ margin: '0.5rem 0 0.2rem 0', fontSize: '1rem' }}>{title}</h2>
          {weather[name].length === 0 && <p style={{ margin: 0 }}>None saved yet.</p>}
          <ol style={{ margin: 0, paddingLeft: '1.5rem' }}>
            {weather[name].map((entry) => (
              <li key={entry.at}>
                <button
                  type="button"
                  onClick={() => onOpen(entry)}
                  style={{ margin: '0.1rem 0', padding: '0.2em 0.6em', fontSize: '0.85rem', textAlign: 'left' }}
                >
                  <strong>{describe(entry)}</strong> · {entry.region.name}
                  <br />
                  {entry.current ? 'Current forecast' : formatMoment(entry.at)}
                </button>
              </li>
            ))}
          </ol>
        </section>
      ))}
    </div>
  )
}

/**
 * Interesting weather: a closed section that loads its lists each time it's opened.
 * @param {(entry: object) => void} onOpen - Called with the entry picked
 */
function InterestingWeather({ onOpen }) {
  const [weather, setWeather] = useState(null)
  const [error, setError] = useState(null)

  const handleToggle = (event) => {
    if (!event.currentTarget.open) return
    setError(null)
    getInterestingWeather()
      .then(setWeather)
      .catch((e) => {
        setWeather(null)
        setError(e.message)
      })
  }

  return (
    <details onToggle={handleToggle} style={{ margin: '0 0 0.5rem 0' }}>
      <summary style={{ cursor: 'pointer' }}>Interesting weather</summary>
      {error && <p role="alert">{error}</p>}
      {!error && !weather && <p>Loading…</p>}
      {weather && <InterestingWeatherLists weather={weather} onOpen={onOpen} />}
    </details>
  )
}

export default InterestingWeather
