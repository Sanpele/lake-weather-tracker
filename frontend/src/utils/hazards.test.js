import { describe, expect, it } from 'vitest'
import { describeVisibility, regionHazards } from './hazards'

const fog = { text: 'Fog patches.', kinds: ['fog'] }

describe('describeVisibility', () => {
  it('uses the stated visibility', () => {
    expect(describeVisibility({ visibility: '1 mile or less in snow', hazards: [fog] })).toBe(
      '1 mile or less in snow'
    )
  })

  it('mentions fog when no visibility is stated', () => {
    expect(describeVisibility({ visibility: null, hazards: [fog] })).toBe(
      'Not stated, but fog is forecast'
    )
  })

  it('is N/A with neither', () => {
    expect(describeVisibility({ visibility: null, hazards: [] })).toBe('N/A')
    expect(describeVisibility({ visibility: null })).toBe('N/A')
  })
})

describe('regionHazards', () => {
  it('gives none when an older backend sends no hazards', () => {
    expect(regionHazards({})).toEqual([])
  })
})
