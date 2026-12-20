/**
 * The text for one Marine warning on a region's card.
 * @param {{name: string, status: string, whole_lake: boolean}} warning - From daily_conditions
 * @returns {string} e.g. "Gale warning in effect" or "Gale watch in effect · whole lake"
 */
export function describeWarning(warning) {
  // Environment Canada words watches as "in effect" too
  const text = `${warning.name} in effect`
  return warning.whole_lake ? `${text} · whole lake` : text
}

/**
 * A region's Marine warnings to show, safe against an older backend that sends none.
 * @param {{warnings?: Array}} conditions - One region's daily_conditions
 * @returns {Array} Warnings, most urgent first, as the backend orders them
 */
export function regionWarnings(conditions) {
  return conditions.warnings ?? []
}
