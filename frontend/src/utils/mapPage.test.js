import { describe, expect, it } from 'vitest'
import { isClassicMap, supportsWebGL2 } from './mapPage'

describe('isClassicMap', () => {
  it.each([
    ['/classic-map', true],
    ['/classic-map/', true],
    ['/', false],
    ['/classic-map/extra', false],
    ['/classic', false]
  ])('%s is the classic map: %s', (pathname, expected) => {
    expect(isClassicMap(pathname)).toBe(expected)
  })
})

describe('supportsWebGL2', () => {
  const documentWith = (getContext) => ({ createElement: () => ({ getContext }) })

  it('is true when a canvas gives a WebGL2 context', () => {
    expect(supportsWebGL2(documentWith((kind) => (kind === 'webgl2' ? {} : null)))).toBe(true)
  })

  it('is false when a canvas gives none', () => {
    expect(supportsWebGL2(documentWith(() => null))).toBe(false)
  })

  it('is false when asking throws', () => {
    expect(
      supportsWebGL2(
        documentWith(() => {
          throw new Error('blocked')
        })
      )
    ).toBe(false)
  })

  it('is false outside a browser', () => {
    expect(supportsWebGL2(null)).toBe(false)
  })
})
