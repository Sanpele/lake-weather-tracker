/**
 * One wave height, e.g. "1.5 m" or "0.5 m or less"
 * @param {{height_m: number, or_less: boolean}} step
 * @returns {string}
 */
export function describeWaveHeight(step) {
  return `${step.height_m} m${step.or_less ? ' or less' : ''}`
}

const height = describeWaveHeight


/**
 * How waves change through the forecast, e.g.
 * "0.5 m or less, building to 1 m this evening, building to 1.5 m late overnight".
 * @param {Array<{when: string, height_m: number, or_less: boolean}>} steps - wave_steps
 * @returns {?string} Display text, or null when the waves don't change
 */
export function describeWaveSteps(steps) {
  if (!steps || steps.length < 2) return null

  const changes = steps.slice(1).map((step, i) => {
    const before = steps[i].height_m
    const verb =
      step.height_m > before ? 'building to' : step.height_m < before ? 'subsiding to' : 'staying at'
    return `${verb} ${height(step)}${step.when ? ` ${step.when}` : ''}`
  })
  return [height(steps[0]), ...changes].join(', ')
}
