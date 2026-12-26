import { useState } from 'react'
import DayPicker from '../components/calendar/DayPicker'
import InterestingWeather from '../components/calendar/InterestingWeather'
import PastDayBanner from '../components/calendar/PastDayBanner'
import LakeSuperiorMap from '../components/map/LakeSuperiorMap'
import MapSection from '../components/map/MapSection'
import WeatherPanel from '../components/weather/WeatherPanel'
import { useDayNavigation } from '../hooks/useDayNavigation'
import { useSelectedDay } from '../hooks/useSelectedDay'
import { useWeather } from '../hooks/useWeather'
import { CLASSIC_MAP_PATH, regionCardId } from '../utils/mapPage'

/**
 * The calendar, map and panel. Map v2 by default; the v1 map on its own page.
 * @param {boolean} classicMap - Show the v1 map
 */
function HomePage({ classicMap = false }) {
  const [selectedArea, setSelectedArea] = useState(null)
  const { today, date, at, selection, selectDay: showDay, selectMoment } = useSelectedDay()
  // Until the selected day is ready, everything below the picker stays on the old one
  const { shownAt, data, loading, error, pending, earliestDate } = useWeather(at, selection)
  const selectDay = (day) => {
    // The v1 map has no way to clear an Area that an Interesting weather entry picked out
    if (classicMap) setSelectedArea(null)
    showDay(day)
  }
  const { previousDay, nextDay } = useDayNavigation({ date, today, earliestDate, pending, selectDay })

  const openInteresting = (entry) => {
    setSelectedArea(entry.region.name)
    if (entry.current) showDay(null)
    else selectMoment(entry.at)
  }

  const selectArea = (area) => {
    setSelectedArea(area)
    const conditions = data?.daily_conditions?.find(({ region }) => region.name === area)
    if (!conditions) return
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    document
      .getElementById(regionCardId(conditions.region.id))
      ?.scrollIntoView({ block: 'nearest', behavior: still ? 'auto' : 'smooth' })
  }

  return (
    <main className="home-page">
      <h1 style={{ margin: '0.5rem 0', fontSize: '2.2em' }}>Lake Superior Weather</h1>
      <DayPicker
        date={date}
        earliestDate={earliestDate}
        today={today}
        onSelect={selectDay}
        onPrevious={previousDay}
        onNext={nextDay}
      />
      <InterestingWeather onOpen={openInteresting} />
      {/* The outline ties the map and panel to the banner's date; the map is 60vw wide */}
      <div style={shownAt ? { outline: '3px solid #1e3a8a', minWidth: '60vw', paddingBottom: '0.5rem' } : undefined}>
        {shownAt && <PastDayBanner at={shownAt} data={data} onBackToToday={() => selectDay(null)} />}
        {classicMap ? (
          <LakeSuperiorMap dailyConditions={data?.daily_conditions} />
        ) : (
          <MapSection dailyConditions={data?.daily_conditions} selectedArea={selectedArea} onSelectArea={selectArea} />
        )}
        <p style={{ margin: '0 0 0.5rem 0', fontSize: '0.8rem' }}>
          <a href={classicMap ? '/' : CLASSIC_MAP_PATH}>{classicMap ? 'Back to the new map' : 'Classic map'}</a>
        </p>
        <WeatherPanel data={data} loading={loading} error={error} selectedArea={selectedArea} />
      </div>
    </main>
  )
}

export default HomePage
