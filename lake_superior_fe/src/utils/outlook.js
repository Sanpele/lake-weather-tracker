import { describeWindValue } from './windUtils'

/**
 * One day of the extended outlook, e.g. "Light → southeast 25 kt late in the day".
 * A day whose wind couldn't be read falls back to Environment Canada's text.
 * @param {{day: string, text: string, steps: Array}} day - From daily_conditions.outlook
 * @returns {string} Display text for the day's wind
 */
export function describeOutlookDay(day) {
  if (day.steps.length === 0) return day.text
  return day.steps
    .map((step) => (step.when ? `${describeWindValue(step)} ${step.when}` : describeWindValue(step)))
    .join(' → ')
}
