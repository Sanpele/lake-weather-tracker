import { useState } from 'react'

/**
 * Moves one day. At either end it stays focusable but does nothing, because some
 * browsers ignore the arrow keys while a disabled button has focus.
 */
function StepButton({ label, symbol, onStep }) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      aria-disabled={!onStep}
      onClick={onStep ?? undefined}
      style={{
        margin: '0 0.3rem',
        padding: '0.1em 0.7em',
        opacity: onStep ? 1 : 0.35,
        cursor: onStep ? 'pointer' : 'default'
      }}
    >
      {symbol}
    </button>
  )
}

/**
 * Picks the day to show, from the first saved day through today.
 */
function DayPicker({ date, earliestDate, today, onSelect, onPrevious, onNext }) {
  // While a date is being typed it can be incomplete or out of range. The draft
  // belongs to the day on screen, so it goes when that changes, such as on Back
  const [draft, setDraft] = useState(null)

  // An older backend doesn't say which days it has
  if (!earliestDate) return null

  const typed = draft?.date === date ? draft.value : null

  const handleChange = (event) => {
    const { value, validity } = event.target
    if (value && validity.valid) {
      setDraft(null)
      onSelect(value)
    } else {
      setDraft({ date, value })
    }
  }

  return (
    <div style={{ margin: '0 0 0.5rem 0' }}>
      <StepButton label="Previous day" symbol="‹" onStep={onPrevious} />
      <label>
        Day:{' '}
        <input
          type="date"
          value={typed ?? date ?? today}
          min={earliestDate}
          max={today}
          onChange={handleChange}
          onBlur={() => setDraft(null)}
          style={{ font: 'inherit' }}
        />
      </label>
      <StepButton label="Next day" symbol="›" onStep={onNext} />
    </div>
  )
}

export default DayPicker
