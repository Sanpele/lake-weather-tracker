import { useState } from 'react'

/**
 * Picks the day to show, from the first saved day through today.
 */
function DayPicker({ date, earliestDate, today, onSelect }) {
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
    <label style={{ display: 'inline-block', margin: '0 0 0.5rem 0' }}>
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
  )
}

export default DayPicker
