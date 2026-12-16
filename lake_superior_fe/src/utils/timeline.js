import { describeWaveHeight } from './waves'
import { describeWindValue } from './windUtils'

/**
 * One timeline row, e.g. { label: "Near midnight", text: "south 25 kt, 2 m" }.
 * The opening row is "At first": the Bulletin may have been issued hours ago.
 * @param {{when: string, wind: ?object, waves: ?object}} entry - From daily_conditions.timeline
 * @returns {{label: string, text: string}}
 */
export function describeTimelineEntry(entry) {
  const label = entry.when ? entry.when.charAt(0).toUpperCase() + entry.when.slice(1) : 'At first'
  const parts = []
  if (entry.wind) parts.push(describeWindValue(entry.wind))
  if (entry.waves) parts.push(describeWaveHeight(entry.waves))
  return { label, text: parts.join(', ') }
}

/**
 * Whether a region has a timeline worth showing: something changes after the start.
 * @param {{timeline?: Array}} conditions
 * @returns {boolean}
 */
export function hasTimeline(conditions) {
  return (conditions.timeline?.length ?? 0) > 1
}
