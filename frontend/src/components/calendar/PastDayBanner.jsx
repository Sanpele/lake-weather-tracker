import { formatMoment, winnipegDate } from '../../utils/calendar'
import { pastDayNotice } from '../../utils/freshness'

/**
 * Says which past moment is on screen, and that it isn't today's current forecast.
 */
function PastDayBanner({ at, data, onBackToToday }) {
  const notice = data && pastDayNotice(data)
  const isToday = winnipegDate(new Date(at)) === winnipegDate(new Date())

  return (
    <div
      role="status"
      style={{
        position: 'sticky',
        top: 0,
        zIndex: 1,
        padding: '0.5rem',
        background: '#1e3a8a',
        color: '#ffffff'
      }}
    >
      Forecast as of <strong>{formatMoment(at)}</strong> (Winnipeg time) · <strong>{isToday ? 'since updated' : 'not today'}</strong>{' '}
      <button
        type="button"
        onClick={onBackToToday}
        style={{ marginLeft: '0.5rem', padding: '0.2em 0.7em', background: '#ffffff', color: '#1e3a8a' }}
      >
        Back to today
      </button>
      {notice && <div style={{ fontSize: '0.85rem' }}>{notice}</div>}
    </div>
  )
}

export default PastDayBanner
