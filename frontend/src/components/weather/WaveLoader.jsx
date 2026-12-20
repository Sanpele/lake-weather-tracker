import './WaveLoader.css'

// Three 80-unit wavelengths, one more than the view shows, so it can roll
const wave = (top) => `M0,${top} q20,-12 40,0 t40,0 t40,0 t40,0 t40,0 t40,0 V48 H0 Z`

/**
 * Rolling waves while conditions load.
 */
function WaveLoader() {
  return (
    <div className="wave-loader" role="status">
      <svg viewBox="0 0 160 48" aria-hidden="true">
        <path className="wave-loader__back" d={wave(20)} fill="#96D5E1" />
        <path className="wave-loader__front" d={wave(30)} fill="#3b8ea5" />
      </svg>
      Loading weather…
    </div>
  )
}

export default WaveLoader
