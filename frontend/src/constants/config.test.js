import { describe, expect, it } from 'vitest'
import { apiUrl } from './config'

describe('apiUrl', () => {
  it('adds a slash when the base address has none', () => {
    expect(apiUrl('daily-conditions/', 'http://localhost:8000')).toBe('http://localhost:8000/daily-conditions/')
  })

  it('keeps a single slash when the base address ends in one', () => {
    expect(apiUrl('daily-conditions/', 'https://example.com/')).toBe('https://example.com/daily-conditions/')
  })
})
