import { formatTime } from '../../utils/freshness'
import { describeOutlookDay } from '../../utils/outlook'

/**
 * One Bulletin's text and when Environment Canada issued it.
 * Phrases like "this evening" only make sense next to the issue time.
 */
function BulletinText({ label, bulletin }) {
  return (
    <p style={{ margin: '0.3rem 0' }}>
      <strong>{label}</strong>
      {bulletin.issued_at && <> (issued {formatTime(bulletin.issued_at)})</>}
      {': '}
      {bulletin.text}
    </p>
  )
}

/**
 * The extended forecast's wind, one line per day.
 */
function Outlook({ days }) {
  return (
    <>
      <p style={{ margin: '0.3rem 0 0.1rem 0' }}><strong>Outlook</strong></p>
      <ul style={{ margin: 0, paddingLeft: '1.1rem' }}>
        {days.map((day) => (
          <li key={day.day}>
            {day.day}: {describeOutlookDay(day)}
          </li>
        ))}
      </ul>
    </>
  )
}

/**
 * A region's longer details, collapsed by default.
 */

function RegionMore({ conditions }) {
  const { forecast_text: forecast, wave_text: waves } = conditions
  // An older backend sends neither field
  if (forecast === undefined && waves === undefined) return null

  return (
    <details style={{ marginTop: '0.3rem', textAlign: 'left' }}>
      <summary style={{ cursor: 'pointer', textAlign: 'center' }}>More</summary>
      {forecast ? (
        <BulletinText label="Forecast" bulletin={forecast} />
      ) : (
        <p style={{ margin: '0.3rem 0' }}>No forecast Bulletin in the latest feed.</p>
      )}
      {waves && <BulletinText label="Waves" bulletin={waves} />}
      {conditions.outlook?.length > 0 && <Outlook days={conditions.outlook} />}

    </details>
  )
}

export default RegionMore
