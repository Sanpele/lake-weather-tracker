import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import MapSection from './MapSection'

describe('MapSection', () => {
  it('shows the classic map where Map v2 cannot be drawn', () => {
    // Outside a browser there's no WebGL2, as on a browser without it
    const html = renderToStaticMarkup(
      <MapSection dailyConditions={[]} selectedArea={null} onSelectArea={() => {}} />
    )

    expect(html).toContain('class="lake-superior-map"')
    expect(html).not.toContain('lake-map-v2')
  })
})
