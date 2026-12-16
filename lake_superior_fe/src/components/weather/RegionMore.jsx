import { formatTime } from '../../utils/freshness'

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
    </details>
  )
}

export default RegionMore
