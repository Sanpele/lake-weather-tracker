import DayPicker from '../components/calendar/DayPicker'
import PastDayBanner from '../components/calendar/PastDayBanner'
import LakeSuperiorMap from '../components/map/LakeSuperiorMap'
import WeatherPanel from '../components/weather/WeatherPanel'
import { useSelectedDay } from '../hooks/useSelectedDay'
import { useWeather } from '../hooks/useWeather'

function HomePage() {
  const { today, date, at, selectDay } = useSelectedDay()
  const { data, loading, error, earliestDate } = useWeather(at)

  return (
    <main className="home-page">
      <h1 style={{ margin: '0.5rem 0', fontSize: '2.2em' }}>Lake Superior Weather</h1>
      <DayPicker date={date} earliestDate={earliestDate} today={today} onSelect={selectDay} />
      {/* The outline ties the map and panel to the banner's date; the map is 60vw wide */}
      <div style={at ? { outline: '3px solid #1e3a8a', minWidth: '60vw', paddingBottom: '0.5rem' } : undefined}>
        {at && <PastDayBanner at={at} data={data} onBackToToday={() => selectDay(null)} />}
        <LakeSuperiorMap dailyConditions={data?.daily_conditions} />
        <WeatherPanel data={data} loading={loading} error={error} />
      </div>
    </main>
  )
}

export default HomePage
