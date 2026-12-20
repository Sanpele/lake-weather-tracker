import { describe, expect, it } from 'vitest'
import { describeTimelineEntry, hasTimeline } from './timeline'

const south = (speed_knots) => ({ when: '', state: 'reported', from_direction: 'south', speed_knots })
const waves = (height_m, or_less = false) => ({ when: '', height_m, or_less })

describe('describeTimelineEntry', () => {
  it('labels the opening row "At first" and gives wind and waves', () => {
    expect(describeTimelineEntry({ when: '', wind: south(15), waves: waves(0.5, true) })).toEqual({
      label: 'At first',
      text: 'south 15 kt, 0.5 m or less'
    })
  })

  it('capitalises the time phrase and gives only what changes', () => {
    expect(describeTimelineEntry({ when: 'near midnight', wind: south(25), waves: null })).toEqual({
      label: 'Near midnight',
      text: 'south 25 kt'
    })
    expect(describeTimelineEntry({ when: 'this evening', wind: null, waves: waves(2) })).toEqual({
      label: 'This evening',
      text: '2 m'
    })
  })
})

describe('hasTimeline', () => {
  it('needs something after the opening row', () => {
    expect(hasTimeline({ timeline: [{}, {}] })).toBe(true)
    expect(hasTimeline({ timeline: [{}] })).toBe(false)
    expect(hasTimeline({})).toBe(false)
  })
})
