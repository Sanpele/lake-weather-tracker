import { describe, expect, it } from 'vitest'
import { describeWaveSteps } from './waves'

const step = (height_m, when = '', or_less = false) => ({ when, height_m, or_less })

describe('describeWaveSteps', () => {
  it('describes building and subsiding waves with their time phrases', () => {
    expect(
      describeWaveSteps([step(0.5, '', true), step(1, 'this evening'), step(0.5, 'Monday morning')])
    ).toBe('0.5 m or less, building to 1 m this evening, subsiding to 0.5 m Monday morning')
  })

  it('says when a change keeps the same height', () => {
    expect(describeWaveSteps([step(1), step(1, 'near noon Wednesday')])).toBe(
      '1 m, staying at 1 m near noon Wednesday'
    )
  })

  it('gives nothing when the waves do not change', () => {
    expect(describeWaveSteps([step(1)])).toBeNull()
    expect(describeWaveSteps([])).toBeNull()
    expect(describeWaveSteps(undefined)).toBeNull()
  })
})
