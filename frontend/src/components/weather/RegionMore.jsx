import { formatTime as formatLocalTime } from '../../utils/freshness'
import { describeOutlookDay } from '../../utils/outlook'
import { describeTimelineEntry, hasTimeline } from '../../utils/timeline'

/**
 * One Bulletin's text and when Environment Canada issued it.
 * Phrases like "this evening" only make sense next to the issue time.
 */
function BulletinText({ label, bulletin, formatTime }) {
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
 * How wind and waves change through the forecast period, in time order.
 */
function Timeline({ entries }) {
  return (
    <>
      <p style={{ margin: '0.3rem 0 0.1rem 0' }}><strong>Timeline</strong></p>
      <ul style={{ margin: 0, paddingLeft: '1.1rem' }}>
        {entries.map((entry) => {
          const { label, text } = describeTimelineEntry(entry)
          return (
            <li key={label}>
              {label}: {text}
            </li>
          )
        })}
      </ul>
    </>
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

function RegionMore({ conditions, formatTime = formatLocalTime }) {
  const { forecast_text: forecast, wave_text: waves } = conditions
  // An older backend sends neither field
  if (forecast === undefined && waves === undefined) return null

  return (
    <details style={{ marginTop: '0.3rem', textAlign: 'left' }}>
      <summary style={{ cursor: 'pointer', textAlign: 'center' }}>More</summary>
      {hasTimeline(conditions) && <Timeline entries={conditions.timeline} />}
      {conditions.outlook?.length > 0 && <Outlook days={conditions.outlook} />}
      {/* Environment Canada's own wording last, as the reference for everything above */}
      {forecast ? (
        <BulletinText label="Forecast" bulletin={forecast} formatTime={formatTime} />
      ) : (
        <p style={{ margin: '0.3rem 0' }}>No forecast Bulletin in the feed.</p>
      )}
      {waves && <BulletinText label="Waves" bulletin={waves} formatTime={formatTime} />}
    </details>

  )
}

export default RegionMore
