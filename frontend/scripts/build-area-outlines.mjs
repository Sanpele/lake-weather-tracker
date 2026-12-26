/**
 * Builds src/components/map/v2/areaOutlines.json, the outlines Map v2 draws.
 *
 *   node scripts/build-area-outlines.mjs
 *
 * Needs `unzip`. Downloads land in scripts/.cache/ (ignored by git) and are reused.
 *
 * - Each Area's outline comes from Environment Canada's MSC Geography Package
 *   (water_MarSubZone, coarse), whose names match our Areas exactly. They cover
 *   Canadian waters only. Licence: ECCC Data Servers End-use Licence, with
 *   attribution (https://eccc-msc.github.io/open-data/en/licence/).
 * - Each lake's whole outline, which keeps the wind arrows on the water, comes
 *   from Natural Earth's 10m lakes. Public domain.
 *
 * To add a lake (#66), add its Areas and name below and run this again.
 */
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import * as shapefile from 'shapefile'

const AREAS = ['Western Lake Superior', 'Eastern Lake Superior']
const LAKES = ['Lake Superior']

const ECCC_ZIP =
  'https://dd.weather.gc.ca/today/meteocode/geodata/version_6.15.0/MSC_Geography_Pkg_V6_15_0_Water_Unproj.zip'
const ECCC_LAYER = 'water_MarSubZone_coarse_unproj'
const NATURAL_EARTH_ZIP = 'https://naciscdn.org/naturalearth/10m/physical/ne_10m_lakes.zip'
const NATURAL_EARTH_LAYER = 'ne_10m_lakes'

// About 10 m, far finer than the outlines themselves
const DECIMALS = 4

const here = dirname(fileURLToPath(import.meta.url))
const cache = join(here, '.cache')
const output = join(here, '..', 'src', 'components', 'map', 'v2', 'areaOutlines.json')

/** Download a zip once and unzip one layer's .shp and .dbf from it. */
async function fetchLayer(url, layer) {
  mkdirSync(cache, { recursive: true })
  const zip = join(cache, url.split('/').pop())
  if (!existsSync(zip)) {
    console.log(`Downloading ${url}`)
    const response = await fetch(url)
    if (!response.ok) throw new Error(`${url}: ${response.status}`)
    writeFileSync(zip, Buffer.from(await response.arrayBuffer()))
  }
  const files = ['shp', 'dbf'].map((extension) => `${layer}.${extension}`)
  // -j drops folders inside the zip, -o overwrites without asking
  execFileSync('unzip', ['-j', '-o', '-q', zip, ...files.map((file) => `*${file}`), '-d', cache])
  return files.map((file) => join(cache, file))
}

async function readFeatures(url, layer, keep) {
  const [shp, dbf] = await fetchLayer(url, layer)
  const collection = await shapefile.read(shp, dbf, { encoding: 'utf-8' })
  return collection.features.filter(keep)
}

const round = (value) => Number(value.toFixed(DECIMALS))
const roundCoordinates = (coordinates) =>
  typeof coordinates[0] === 'number' ? coordinates.map(round) : coordinates.map(roundCoordinates)

function outline(feature, properties) {
  return {
    type: 'Feature',
    properties,
    geometry: { type: feature.geometry.type, coordinates: roundCoordinates(feature.geometry.coordinates) }
  }
}

const areas = await readFeatures(ECCC_ZIP, ECCC_LAYER, (f) => AREAS.includes(f.properties.NAME))
const lakes = await readFeatures(NATURAL_EARTH_ZIP, NATURAL_EARTH_LAYER, (f) =>
  LAKES.includes(f.properties.name)
)

const missing = [
  ...AREAS.filter((name) => !areas.some((f) => f.properties.NAME === name)),
  ...LAKES.filter((name) => !lakes.some((f) => f.properties.name === name))
]
if (missing.length) throw new Error(`Not found: ${missing.join(', ')}`)

const features = [
  ...lakes.map((f) => outline(f, { kind: 'lake', name: f.properties.name })),
  // Ordered as AREAS lists them, so the file doesn't churn between runs
  ...AREAS.map((name) => outline(areas.find((f) => f.properties.NAME === name), { kind: 'area', name }))
]
mkdirSync(dirname(output), { recursive: true })
writeFileSync(output, JSON.stringify({ type: 'FeatureCollection', features }) + '\n')
console.log(`Wrote ${features.length} outlines to ${output}`)
