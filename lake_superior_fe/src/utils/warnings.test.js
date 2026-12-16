import { describe, expect, it } from 'vitest'
import { describeWarning, regionWarnings } from './warnings'

describe('describeWarning', () => {
  it('names a warning in effect', () => {
    expect(describeWarning({ name: 'Gale warning', status: 'in_effect', whole_lake: false })).toBe(
      'Gale warning in effect'
    )
  })

  it('names a watch the way Environment Canada does', () => {
    expect(describeWarning({ name: 'Strong wind watch', status: 'watch', whole_lake: false })).toBe(
      'Strong wind watch in effect'
    )
  })

  it('marks a Whole-lake warning', () => {
    expect(describeWarning({ name: 'Storm warning', status: 'in_effect', whole_lake: true })).toBe(
      'Storm warning in effect · whole lake'
    )
  })
})

describe('regionWarnings', () => {
  it('gives the warnings the backend sent, in its order', () => {
    const warnings = [{ name: 'Gale warning' }, { name: 'Gale watch' }]
    expect(regionWarnings({ warnings })).toBe(warnings)
  })

  it('gives none when an older backend sends no warnings', () => {
    expect(regionWarnings({})).toEqual([])
  })
})
