import { describe, expect, it } from 'vitest'
import { describeOutlookDay } from './outlook'

const light = { when: '', state: 'light', from_direction: null, speed_knots: null }
const southeast25 = { when: 'late in the day', state: 'reported', from_direction: 'southeast', speed_knots: 25 }

describe('describeOutlookDay', () => {
  it('describes a steady wind', () => {
    const day = { day: 'Sunday', text: '', steps: [{ ...southeast25, when: '' }] }
    expect(describeOutlookDay(day)).toBe('southeast 25 kt')
  })

  it('joins changes in order, with their time phrases', () => {
    expect(describeOutlookDay({ day: 'Monday', text: '', steps: [light, southeast25] })).toBe(
      'Light → southeast 25 kt late in the day'
    )
  })

  it("falls back to Environment Canada's text when the wind couldn't be read", () => {
    expect(describeOutlookDay({ day: 'Tuesday', text: 'Winds unsettled.', steps: [] })).toBe(
      'Winds unsettled.'
    )
  })
})
