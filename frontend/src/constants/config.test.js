import { describe, expect, it } from 'vitest'
import { apiUrl } from './config'

describe('apiUrl', () => {
  it('adds a slash when the base address has none', () => {
    expect(apiUrl('weather-report/', 'http://localhost:8000')).toBe('http://localhost:8000/weather-report/')
  })

  it('keeps a single slash when the base address ends in one', () => {
    expect(apiUrl('weather-report/', 'https://example.com/')).toBe('https://example.com/weather-report/')
  })
})
