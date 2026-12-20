/**
 * App configuration (API base URL, map defaults, etc.)
 * Use import.meta.env for Vite env vars in production.
 */
export const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

/** Join a backend path onto the base address, with one slash between them */
export const apiUrl = (path, base = API_BASE_URL) => `${base.replace(/\/+$/, '')}/${path}`

export const MAP_DEFAULTS = {
  center: [47.0, -87.5],
  zoom: 6,
}
