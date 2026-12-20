import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import WeatherPanel from './WeatherPanel'

describe('WaveLoader', () => {
  it('shows while the panel loads, and tells screen readers', () => {
    const html = renderToStaticMarkup(<WeatherPanel data={null} loading error={null} />)

    expect(html).toContain('role="status"')
    expect(html).toContain('Loading weather…')
    expect(html).toContain('<svg viewBox="0 0 160 48" aria-hidden="true">')
  })
})
