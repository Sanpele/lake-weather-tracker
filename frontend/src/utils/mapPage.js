// The v1 map keeps its own page once Map v2 is on the home page
export const CLASSIC_MAP_PATH = '/classic-map'

/** The id of a region's card in the panel, to scroll to when its Area is clicked */
export const regionCardId = (regionId) => `region-${regionId}`

/**
 * Whether a page path is the classic map's, with or without a trailing slash
 * @param {string} pathname - e.g. window.location.pathname
 */
export function isClassicMap(pathname) {
  return pathname.replace(/\/+$/, '') === CLASSIC_MAP_PATH
}

/**
 * Whether the browser can draw Map v2, which needs WebGL2
 * @param {?Document} doc - The page's document, or none outside a browser
 */
export function supportsWebGL2(doc = globalThis.document) {
  if (!doc) return false
  try {
    return Boolean(doc.createElement('canvas').getContext('webgl2'))
  } catch {
    return false
  }
}
