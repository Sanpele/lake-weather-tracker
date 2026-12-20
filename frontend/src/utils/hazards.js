/**
 * A region's visibility line. When the forecast states no visibility but
 * mentions fog, say so rather than showing nothing useful.
 * @param {{visibility: ?string, hazards?: Array<{kinds: string[]}>}} conditions
 * @returns {string} Display text
 */
export function describeVisibility(conditions) {
  if (conditions.visibility) return conditions.visibility
  const fog = (conditions.hazards ?? []).some((hazard) => hazard.kinds.includes('fog'))
  return fog ? 'Not stated, but fog is forecast' : 'N/A'
}

/**
 * A region's weather and hazard lines, safe against an older backend that sends none.
 * @param {{hazards?: Array}} conditions
 * @returns {Array<{text: string, kinds: string[]}>}
 */
export function regionHazards(conditions) {
  return conditions.hazards ?? []
}
