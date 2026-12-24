# Map library and map styles (issue #63)

Research for [#63](https://github.com/Sanpele/lake-weather-tracker/issues/63). All sources checked **2026-12-23**. Anything marked **unverified** I could not confirm from a primary source.

Scope from the user (settled): Map v2 starts with Lake Superior's two Areas but loads Area outlines from data. It keeps today's drifting wind arrows: clipped to the lake, blended where Areas meet, and turned off for reduced motion. Pan and zoom are limited to the Great Lakes. Hovering an Area highlights it, and clicking it selects that Area's existing panel. The default style is plain and light, with one optional alternative. Free tiers are preferred, but an API key is fine if the best option needs one.

## Bottom line

- **Library: MapLibre GL JS v6**, used through **`@vis.gl/react-maplibre`** (react-map-gl 8.x). It is the only option here that draws vector basemaps natively. That gives the cleanest plain style and smooth fractional zoom, and it supports clickable GeoJSON polygons with hover highlights (`setFeatureState`). Runtime style switching uses `setStyle`. React 19 and MapLibre v6 are both supported.
- **Wind arrows: keep the current SVG approach as an overlay.** Draw the SVG above the map, project the lake outline and arrow grid with `map.project()` whenever the camera moves, and keep `<clipPath>`, the gradient `<mask>` and the CSS drift animation largely as they are. WebGL (custom layer or `CanvasSource`) is the fallback if storm playback (#111) needs more speed.
- **Basemap: OpenFreeMap "Positron"** as the default. It is plain and light, with no key, no account, no request limits, and commercial use allowed. The alternative style could be OpenFreeMap "Liberty", "Bright" or "Dark". The risk is that it has no SLA. Fallback: self-host a Great Lakes extract of Protomaps PMTiles (white or grayscale flavour) as a static file on Vercel.
- **Area outlines: MSC Geography Package, `water_MarSubZone`** (Datamart `meteocode/geodata/version_6.15.0`). Its `NAME` field holds exactly our Area strings ("Eastern Lake Superior", "Western Lake Superior", "Northern Georgian Bay", and so on), and `water_MarStdZone` holds the whole-feed names ("Lake Superior"). Licence: ECCC Data Servers End-use Licence, with attribution. **Catch:** these polygons cover **Canadian waters only**. For whole-lake arrow clipping, use Natural Earth lakes (public domain).
- **Main reason:** MapLibre plus OpenFreeMap gives a plain vector look with no key and no quota. The government polygons match our Area names one to one, so Areas can load from data without hand-drawing.

## Comparison table

| | **MapLibre GL JS** | **Leaflet** | **OpenLayers** |
|---|---|---|---|
| Current version | [v6.23.1](https://github.com/maplibre/maplibre-gl-js/releases/tag/v6.23.1) (2026-12-21); v5 line still patched ([v5.24.2](https://github.com/maplibre/maplibre-gl-js/releases/tag/v5.24.2), 2026-12-14) | Stable [v1.9.4](https://github.com/Leaflet/Leaflet/releases/tag/v1.9.4) (**2023-05-18**); [v2.0.0-beta.6](https://github.com/Leaflet/Leaflet/releases/tag/v2.0.0-beta.6) (2026-12-03) | [v10.11.0](https://github.com/openlayers/openlayers/releases/tag/v10.11.0) (2026-10-04) |
| Licence | BSD-3-Clause ([package.json](https://cdn.jsdelivr.net/npm/maplibre-gl@6.23.1/package.json), [LICENSE](https://github.com/maplibre/maplibre-gl-js/blob/main/LICENSE.txt)) | BSD-2-Clause ([repo](https://github.com/Leaflet/Leaflet)) | BSD-2-Clause ([openlayers.org](https://openlayers.org/)) |
| JS size, gzip (measured, see note) | `maplibre-gl.mjs` 270 KB + worker 144 KB (loaded separately) + CSS 10 KB | 42 KB + CSS 3.5 KB | full `ol.js` build 298 KB (ES-module imports tree-shake smaller) |
| Tiles | Vector tiles natively (also raster) | Raster natively; vector only through plugins | Vector and raster ([openlayers.org](https://openlayers.org/)) |
| Rendering | WebGL; **WebGL2 required from v6** ([v6.0.0 notes](https://github.com/maplibre/maplibre-gl-js/releases/tag/v6.0.0)) | DOM, SVG by default, Canvas optional ([reference](https://leafletjs.com/reference.html)) | Canvas 2D and WebGL ([openlayers.org](https://openlayers.org/)) |
| Zoom/pan | Smooth fractional zoom, vector labels redrawn at each zoom | Tile-based; fractional zoom via `zoomSnap`/`zoomDelta` ([reference](https://leafletjs.com/reference.html)) | Smooth, fractional |
| Clickable GeoJSON + hover | `fill` layer + `mousemove`/`mouseleave` + `setFeatureState` ([example](https://maplibre.org/maplibre-gl-js/docs/examples/create-a-hover-effect/), [click example](https://maplibre.org/maplibre-gl-js/docs/examples/show-polygon-information-on-click/)) | `L.geoJSON` with per-layer `pointerover`/`click` events ([reference](https://leafletjs.com/reference.html)) | Yes (vector layers + select interaction); not researched in depth |
| Switch base style at runtime | `map.setStyle(url, {diff, transformStyle})`; you re-add your own layers via `transformStyle` ([Map API](https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/)) | Swap `L.tileLayer` (layers control) | `ol-mapbox-style` `apply()` ([OpenFreeMap quick start](https://openfreemap.org/quick_start/)) |
| Custom animated layer | SVG/HTML overlay synced to camera; `CanvasSource` with `animate`; WebGL `CustomLayerInterface`; symbol layer with animated `icon-translate` | Custom `L.Layer` in a pane; SVG fits naturally | Canvas/WebGL layers; not researched in depth |
| React 19 | [`@vis.gl/react-maplibre` 8.1.3](https://github.com/visgl/react-map-gl/releases/tag/v8.1.3), peer `react >=16.3`, `maplibre-gl >=4`; v6 fix shipped in 8.1.2 ([#2597](https://github.com/visgl/react-map-gl/issues/2597)) | [react-leaflet 5.0.0](https://github.com/PaulLeCam/react-leaflet/releases/tag/v5.0.0) peer `react ^19`, `leaflet ^1.9`; **Hippocratic-2.1 licence** | No official wrapper (not researched) |
| Accessibility | `KeyboardHandler`: +/− zoom, arrows pan, Shift for rotate/pitch ([docs](https://maplibre.org/maplibre-gl-js/docs/API/classes/KeyboardHandler/)); `easeTo`/`flyTo` respect reduced motion ([Map API](https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/)) | Best documented: keyboard by default, focusable markers, `translate`, guidance ([accessibility guide](https://leafletjs.com/examples/accessibility/)) | Not researched |

Size note: I fetched the published files from jsDelivr and ran `gzip -9 | wc -c` on 2026-12-23. MapLibre v6 ships ESM only and no longer publishes a UMD bundle ([v6.0.0 notes](https://github.com/maplibre/maplibre-gl-js/releases/tag/v6.0.0)). Neither project publishes a first-party size figure that I found. Measured files: `maplibre-gl@6.23.1/dist/maplibre-gl.mjs`, `…/maplibre-gl-worker.mjs`, `leaflet@1.9.4/dist/leaflet.js`, `ol@10.11.0/dist/ol.js`. (`pmtiles@4.5.0/dist/pmtiles.js` is 8 KB gzip, for the self-host option.)

## 1. Library comparison

### MapLibre GL JS

- **Version, licence and distribution.** The latest release is v6.23.1, 2026-12-21 ([releases](https://github.com/maplibre/maplibre-gl-js/releases)), under BSD-3-Clause.
  - v6.0.0 (2026-07-22) went **ESM only** and **requires WebGL2**. When WebGL is unavailable, the map now reports an `error` event ([v6.0.0 notes](https://github.com/maplibre/maplibre-gl-js/releases/tag/v6.0.0)).
  - The v5 line is still getting patch releases ([v5.24.2](https://github.com/maplibre/maplibre-gl-js/releases/tag/v5.24.2)).
- **Vite setup.** The docs give a Vite-specific worker import, `import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'; setWorkerUrl(workerUrl);` ([docs](https://maplibre.org/maplibre-gl-js/docs/)). The required CSP is `worker-src 'self'; img-src data: blob: 'self'` (same page).
- **Clickable Areas with hover.** Add the Area GeoJSON as a source with a `fill` layer and a `line` layer.
  - On `mousemove`, call `setFeatureState({hover: true})` and drive `fill-opacity` from feature state ([hover example](https://maplibre.org/maplibre-gl-js/docs/examples/create-a-hover-effect/)). On `click`, read `e.features[0].properties.NAME` and select that Area's panel ([click example](https://maplibre.org/maplibre-gl-js/docs/examples/show-polygon-information-on-click/)).
  - The example needs features to have a top-level `id`. That comes from the example code; I did not check the docs for `promoteId`.
- **Pan and zoom limits.** These are map options (`maxBounds`, `minZoom`/`maxZoom`). They are part of the Map API ([Map API](https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/)), but I did not quote them individually. react-map-gl 8.2.0-beta.1 fixes clearing `maxBounds` ([release](https://github.com/visgl/react-map-gl/releases/tag/v8.2.0-beta.1)).
- **Switching styles.** `setStyle(style, {diff: true})` applies only what changed. Sprite or glyph changes force a full rebuild. The `transformStyle(previous, next)` hook is how you carry your own sources and layers (the Areas) into the new style ([Map API](https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/)). The docs don't say outright that added layers are dropped. The `transformStyle` example implies you must copy them yourself.
- **Wind arrows: four ways to draw them.**
  1. **SVG overlay synced to the camera (recommended to start).** Put an absolutely positioned `<svg>` over the map canvas with `pointer-events: none` so hover and click reach the Area layer underneath.
     - On `move`, convert the lake outline (lng/lat) to screen points with `map.project()` and rebuild the `<clipPath>` path. Lay out the arrow grid in screen pixels as `layOutArrows` does today. The CSS `wind-drift` animation, gradient `<mask>` blending and `prefers-reduced-motion` rule carry over unchanged.
     - This reuses `WindArrow.jsx`, `WindArrow.css` and most of `windUtils.js`, and stays testable in vitest/jsdom. The library pieces are documented in the Map API; the overlay pattern itself is my design inference, not a documented MapLibre example.
     - Cost: React re-renders the overlay on every camera move. With roughly 100 arrows this should be fine, but it is **unverified** on low-end phones.
  2. **`CanvasSource` with `animate: true`.** Draw arrows into a 2D `<canvas>` anchored to the lake's bounding box. The map copies the canvas into the map on every frame (`play()`/`pause()`) ([CanvasSource](https://maplibre.org/maplibre-gl-js/docs/API/classes/CanvasSource/), [example](https://maplibre.org/maplibre-gl-js/docs/examples/add-a-canvas-source/)).
     - Clipping uses a canvas `Path2D` clip, and blending uses a canvas gradient. Arrows then scale with zoom, which may not be wanted.
  3. **Symbol layer.** Use an arrow icon (`addImage`) with `icon-rotate` driven by data ([style spec](https://maplibre.org/maplibre-style-spec/layers/)), and animate the drift by setting the `icon-translate` paint property each frame. `icon-translate` is not data-driven, so it is one offset per layer, which means one layer per Area (same page).
     - The style spec has **no clip or mask layer** (same page). Arrows can't be cut at the shoreline, only kept off it by placing points inside the polygon. Blending at the Area boundary would need opacity tricks. This is a poor fit for the current look.
  4. **WebGL `CustomLayerInterface`.** Draw into the map's GL context each frame and call `triggerRepaint()` to keep animating ([CustomLayerInterface](https://maplibre.org/maplibre-gl-js/docs/API/interfaces/CustomLayerInterface/), [example](https://maplibre.org/maplibre-gl-js/docs/examples/add-a-custom-style-layer/)).
     - This is the fastest option, a candidate for many days of storm playback (#111), but it means writing shaders and the stencil/mask yourself.
- **deck.gl on top.** `@deck.gl/maplibre` `MapLibreOverlay` supports MapLibre v4.5.1, v5 and v6, in interleaved mode (shared WebGL2 context) or overlaid mode ([deck.gl guide](https://deck.gl/docs/developer-guide/base-maps/using-with-maplibre)). The current version is [v9.4.3](https://github.com/visgl/deck.gl/releases/tag/v9.4.3), MIT, with v10 in RC.
  - Not worth adding for Map v2. Revisit for #111 only if option 1 or 2 is too slow. The guide doesn't cover animated-arrow layers, so its fit is **unverified**.
- **Mobile performance.** WebGL vector rendering is the library's design point. I found no first-party mobile benchmark (**unverified**). WebGL2 is now a hard requirement ([v6.0.0 notes](https://github.com/maplibre/maplibre-gl-js/releases/tag/v6.0.0)).
- **React.** `@vis.gl/react-maplibre` 8.1.3 has peer deps `react >=16.3.0`, `react-dom >=16.3.0` and `maplibre-gl >=4.0.0` (npm registry, `npm view`).
  - The MapLibre 6 breakage ([#2597](https://github.com/visgl/react-map-gl/issues/2597)) was fixed in 8.1.2.
  - 8.1.3 is marked side-effect free for tree-shaking ([release](https://github.com/visgl/react-map-gl/releases/tag/v8.1.3)). 8.2.0-beta (2026-12-21/22) adds fixes for controlled state and React `<Activity>` ([beta.1](https://github.com/visgl/react-map-gl/releases/tag/v8.2.0-beta.1)).
  - Licence: MIT-style ([LICENSE](https://github.com/visgl/react-map-gl/blob/master/LICENSE)).
  - Alternative: no wrapper. Plain `maplibre-gl` inside one `useEffect` is a small amount of code for one map.

### Leaflet

- **Version and licence.** The last stable release is **v1.9.4 from May 2023**. 2.0 is in beta, at beta.6 on 2026-12-03 ([releases](https://github.com/Leaflet/Leaflet/releases)). The online reference already documents 2.0.0-beta.6 ([reference](https://leafletjs.com/reference.html)). BSD-2-Clause.
- **Strengths.** It is small (42 KB gzip) and needs no WebGL. Vector layers are SVG by default ([reference](https://leafletjs.com/reference.html)), so the current SVG arrows port naturally into a custom layer or pane. It has the best accessibility guidance of the three ([guide](https://leafletjs.com/examples/accessibility/)).
- **Weaknesses for us.**
  - **Basemaps.** Leaflet shows raster tiles natively. For a plain *vector* basemap such as OpenFreeMap you need [`@maplibre/maplibre-gl-leaflet`](https://github.com/maplibre/maplibre-gl-leaflet), which loads MapLibre anyway, so you ship both libraries ([OpenFreeMap quick start](https://openfreemap.org/quick_start/)). Its peer deps are `leaflet ^1.9.3`, `maplibre-gl ^2…^6` (npm registry).
  - **Vector plugins.** [Leaflet.VectorGrid](https://github.com/Leaflet/Leaflet.VectorGrid) is effectively unmaintained: npm 1.3.0, last modified 2022 (npm registry). [protomaps-leaflet](https://github.com/protomaps/protomaps-leaflet) (BSD-3, v5.1.0) is an option for PMTiles.
  - **Zoom.** Raster tiles look softer between zoom levels than vector tiles (general property; no source quoted).
- **React.** react-leaflet 5.0.0 (Dec 2024) has peer deps `react ^19.0.0`, `leaflet ^1.9.0` (npm registry). 6.0.0-beta.1 (2026-12-07) targets Leaflet 2.0 beta and React 19.3 ([release](https://github.com/PaulLeCam/react-leaflet/releases/tag/v6.0.0-beta.1)).
  - **Its licence is the Hippocratic License 2.1** ([package.json](https://github.com/PaulLeCam/react-leaflet/blob/master/packages/react-leaflet/package.json), [LICENSE](https://github.com/PaulLeCam/react-leaflet/blob/master/LICENSE.md)). That is an ethical-use licence, not a standard permissive one. It is probably fine for a portfolio, but worth knowing.

### OpenLayers (brief)

- [v10.11.0](https://github.com/openlayers/openlayers/releases/tag/v10.11.0), BSD-2-Clause. It renders GeoJSON and Mapbox vector tiles with Canvas 2D or WebGL, with "mobile support out of the box" ([openlayers.org](https://openlayers.org/)). It can load MapLibre/Mapbox styles through `ol-mapbox-style` ([OpenFreeMap quick start](https://openfreemap.org/quick_start/)).
- Very capable but heavier: 298 KB gzip for the full build. It is GIS-oriented and has no maintained first-party React wrapper (not researched further). There is no advantage over MapLibre for our needs.

## 2. Free plain basemaps

| Provider | Cost / limits | Key? | Terms (portfolio use) | Plain light style | Works with |
|---|---|---|---|---|---|
| **OpenFreeMap** | Free; "no limits on the number of map views or requests" | **None**: "no registration … no API keys, and no cookies" | Commercial use "Yes"; attribution required; **no SLA**; funded by donations ([openfreemap.org](https://openfreemap.org/)) | **Positron**; also Bright, Liberty, Dark, Fiord, 3D | MapLibre directly; Leaflet only via maplibre-gl-leaflet; OpenLayers via ol-mapbox-style ([quick start](https://openfreemap.org/quick_start/)). Vector only; raster isn't mentioned |
| **Protomaps (self-host PMTiles)** | Free (your hosting). Planet ≈120 GB; cut a region with `pmtiles extract --bbox=… --maxzoom=…` ([downloads](https://docs.protomaps.com/basemaps/downloads), [CLI](https://docs.protomaps.com/pmtiles/cli)) | None | Tiles are an ODbL "Produced Work"; OSM attribution required ([downloads](https://docs.protomaps.com/basemaps/downloads)); code BSD-3 | **white**, **grayscale** (made for data vis), light, dark, black ([flavors](https://docs.protomaps.com/basemaps/flavors)) | MapLibre, Leaflet (protomaps-leaflet), OpenLayers ([docs index](https://docs.protomaps.com/deploy/)) |
| Protomaps hosted API | Free for **non-commercial** use; commercial use needs a GitHub sponsorship; no numeric limit stated | Yes, and keys **can be restricted to allowed sites** | ([protomaps.com/api](https://protomaps.com/api)) | Same flavours | Same |
| **MapTiler Cloud Free** | $0; 5k map sessions/month, 100k API requests/month; **service pauses until next month** when exceeded | Yes; can be secured with **Allowed HTTP origins** ([key docs](https://docs.maptiler.com/cloud/api/authentication-key/)) | "personal, or non-commercial use"; **MapTiler logo required** ([pricing](https://www.maptiler.com/cloud/pricing/)) | Style list not verified (docs only show `streets-v4`) ([maps API](https://docs.maptiler.com/cloud/api/maps/)) | MapLibre (vector); Leaflet via raster XYZ ([maps API](https://docs.maptiler.com/cloud/api/maps/)) |
| **Stadia Maps Free** | 200,000 credits/month, no overage; **"Commercial use not allowed"** ([pricing](https://stadiamaps.com/pricing/)) | **Domain auth, so no key in the frontend**; keyless localhost with strict rate limits ([auth docs](https://docs.stadiamaps.com/authentication/)) | Non-commercial portfolio is OK under the free plan | **Alidade Smooth** (muted, few POIs), Stamen Toner Lite ([themes](https://docs.stadiamaps.com/themes/)) | Both (vector and raster offered; per-style availability not stated on the themes page) |
| **CARTO basemaps** | Free non-commercial up to 5M tile requests/month; free commercial up to 1M; revocable (terms updated 2026-09-29) | **Now requires a CARTO API key** ([terms §3, §8](https://carto.com/legal/basemap-terms/), [repo](https://github.com/CartoDB/basemap-styles)); domain restriction **unverified** | Attribution to OSM and CARTO, "prominent and conspicuous" ([terms §13](https://carto.com/legal/basemap-terms/)) | **Positron**, Voyager, Dark Matter (+ `-nolabels`) | Leaflet (raster URL) and MapLibre (GL style URL) ([repo](https://github.com/CartoDB/basemap-styles)) |
| **OSM standard tiles** | Free, best-effort, **no SLA**; access "may be blocked without prior notice" | None, but needs an identifying User-Agent/Referer | Visible attribution; no bulk or offline use; heavy use discouraged; suggests other providers or self-hosting if you can't comply ([tile policy](https://operations.osmfoundation.org/policies/tiles/)) | No. The standard style is busy, not plain | Leaflet (raster); MapLibre as a raster source |

Notes:

- **Self-hosting PMTiles on Vercel.**
  - PMTiles needs HTTP range requests. A Vercel-served static file answered `Range: bytes=0-99` with `HTTP/2 206`, `accept-ranges: bytes`, `server: Vercel` (my `curl` against `nextjs.org/favicon.ico`, 2026-12-23). That is an observation, not a documented guarantee. The Protomaps deploy page lists Cloudflare, AWS, GCP and Azure, not Vercel, and notes that plain static PMTiles get no edge caching ([deploy](https://docs.protomaps.com/deploy/)).
  - Vercel Hobby caps static file uploads for CLI deployments at 100 MB ([limits](https://vercel.com/docs/limits)). A Great Lakes extract at moderate max zoom *should* fit, but **the size is unverified** until someone runs `pmtiles extract`. Vercel's Hobby bandwidth allowance is **unverified**.
- **Quotas at portfolio traffic.** OpenFreeMap has no quota. MapTiler's 5k sessions/month is the only limit a portfolio could plausibly hit, for example if a post gets shared, and then the map stops until next month. Stadia's 200k credits and CARTO's 5M tile requests are comfortable.
- **Attribution.** MapLibre's attribution control adds OpenFreeMap's credit automatically ([openfreemap.org](https://openfreemap.org/)). We also need an ECCC data credit for the Area polygons (see §3).

## 3. Boundaries for clickable Areas

**Yes. ECCC publishes them, and the names match our Areas exactly.**

- **Dataset:** the *MSC Geography Package* ("MSC Geography Pkg"), version **6.15.0** (files dated 2026-07-22; the readme says it matches the environment expected to be operational in November 2026).
  - Location: MSC Datamart, `https://dd.weather.gc.ca/today/meteocode/geodata/version_6.15.0/` ([listing](https://dd.weather.gc.ca/today/meteocode/geodata/version_6.15.0/)).
  - Docs: `Documentation/MSC_GIS_Readme_V6_15_0_E.docx` and the `Errata_and_Planned_Changes` file in the same folder.
  - Discovery record: WMO WIS2 "Marine Standard Forecast Zones" ([record](https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items/urn:wmo:md:ca-eccc-msc:92c24ae8-3e3a-4264-b8b0-a2a53448f186)).
  - I did **not** find it on open.canada.ca: a CKAN `package_search` for "marine forecast zones" returned unrelated datasets.
- **Files:** `MSC_Geography_Pkg_V6_15_0_Water_Unproj.zip` (38 MB, shapefiles in NAD83 lat/long; I checked the `.prj`). There are also `_Proj` (Lambert conformal conic), `_KMZ` and `_Geometry` variants.
  - **`water_MarSubZone_*`**, "Marine Sub Areas", has one polygon per Area. From its `.dbf` (I parsed it):

    | CLC | NAME | NOM |
    |---|---|---|
    | 002811 | Eastern Lake Superior | lac Supérieur Est |
    | 002812 | Western Lake Superior | lac Supérieur Ouest |
    | 002511 | Northern Georgian Bay | baie Georgienne Nord |
    | 002512 | Southern Georgian Bay | baie Georgienne Sud |
    | 002411 | Northern Lake Huron | lac Huron Nord |
    | 002412 | Southern Lake Huron | lac Huron Sud |
    | 002211 | Eastern Lake Erie | lac Érié Est |
    | 002212 | Western Lake Erie | lac Érié Ouest |
    | 002911 | Eastern Lake Ontario | lac Ontario Est |
    | 002912 | Western Lake Ontario | lac Ontario Ouest |
    | 002310 | Lake St. Clair | lac Sainte-Claire |

  - **`water_MarStdZone_*`**, "Marine Standard": whole-feed polygons named "Lake Superior", "Lake Huron", "Georgian Bay", "Lake Erie" and "Lake Ontario". These would cover the 46 Bulletins whose Area is plain "Lake Superior".
  - Each set comes in four depictions, according to the readme:
    - `detail`: most accurate, keeps small islands. The Lake Superior sub-zones are 631 and 1,391 points across 9 and 46 parts.
    - `coarse`: only the larger islands, one part each (259 and 459 points).
    - `exag`: shorelines pushed outward.
    - `hybrid`: exaggerated shorelines, detailed inland lines (17 and 19 points).
  - For a map, **`coarse`** looks like the right balance (my judgement). Convert it once to GeoJSON (for example with `ogr2ogr` or mapshaper) and commit the result as static data, keyed by `NAME` = our Area string.
- **Important caveat:** the polygons cover **Canadian waters only**.
  - Eastern + Western Lake Superior total 27,935 km² (`AREA_KM2`), the same as the `MarStdZone` "Lake Superior" polygon. Their southern edges sit at about 46.9°N (east) and 48.0°N (west), from shapefile record bounding boxes, so they stop at the international border.
  - Today's SVG splits the *whole* lake at x = 590 (`windUtils.js` `REGION_BOUNDS`). So outlines from data will look different from today's map unless we also draw the US part.
- **Licence:** "Environment and Climate Change Canada Data Servers End-use Licence" (v2.1.1, Aug 2026) ([licence](https://eccc-msc.github.io/open-data/en/licence/)). It is worldwide, royalty-free and perpetual, and allows commercial use. You may copy, modify, publish and distribute.
  - Attribution such as "Data Source: Environment and Climate Change Canada" is required, and you must not imply official endorsement (§5).
  - The licence page doesn't mention the Open Government Licence – Canada, so I can't say they are the same. The WIS2 record links to this licence.
- **Not checked:** whether MSC GeoMet serves these zones as WMS/WFS. Not needed if we commit GeoJSON.

**Whole-lake outline (for clipping arrows across the full lake):**

- **Natural Earth 10m lakes** v5.0.0. Public domain, attribution not required ([terms](https://www.naturalearthdata.com/about/terms-of-use/)). It contains "Lake Superior", "Lake Huron" and the other lakes (I parsed `ne_10m_lakes.dbf`). It is generalised for about 1:30M ([download page](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/)). The *North America supplement* is more detailed (1:5M–1:20M), also public domain (same page). This is the recommended fallback.
- **US side as forecast zones:** NWS Coastal Marine Zones "including the Great Lakes", latest `mz16ap26.zip` ([NWS](https://www.weather.gov/gis/MarineZones)). The page states no licence, so it is **unverified** (US federal data is usually public domain).
- **OSM water polygons:** these **do not** include the Great Lakes, only coastline-bounded seas ([osmdata](https://osmdata.openstreetmap.de/data/water-polygons.html)).
- **NOAA GLERL shoreline:** I found only secondary or library mirrors, not a working first-party download (**unverified**).

## 4. What could make an option a poor fit

- **MapLibre v6 needs WebGL2.** On a device or browser without it, the map fails with an `error` event ([v6.0.0 notes](https://github.com/maplibre/maplibre-gl-js/releases/tag/v6.0.0)). Mitigation: catch the event and show the existing SVG Lake Superior map, which Map v2 keeps on its own page anyway (#64).
- **MapLibre's size.** About 270 KB gzip of main JS, plus a 144 KB worker. Load the Map v2 page lazily (`React.lazy`) so the rest of the site doesn't pay for it.
- **Testing.** vitest's jsdom has no WebGL, so map components will need MapLibre mocked in tests. This is my inference and I haven't tried it. The SVG overlay approach keeps the arrow logic testable without a map.
- **OpenFreeMap has no SLA** and runs on donations ([openfreemap.org](https://openfreemap.org/)). Keep the style URL in config so we can switch to self-hosted PMTiles or Stadia quickly.
- **MapTiler Free** pauses the service when quota runs out and needs a logo ([pricing](https://www.maptiler.com/cloud/pricing/)). That is risky for a public portfolio.
- **Stadia Free** forbids commercial use ([pricing](https://stadiamaps.com/pricing/)). That's fine now, but rules it out if the site ever earns money.
- **CARTO** now needs a key and its free tier is revocable ([terms](https://carto.com/legal/basemap-terms/)).
- **OSM standard tiles** can be blocked without notice, and the style isn't plain ([policy](https://operations.osmfoundation.org/policies/tiles/)).
- **Leaflet:**
  - Stable is 3.5 years old while 2.0 is in beta, so we'd likely migrate soon after adopting.
  - A plain vector basemap needs MapLibre anyway.
  - react-leaflet uses the Hippocratic licence.
- **Key exposure:** only a concern for MapTiler, CARTO and the Protomaps API. MapTiler and Protomaps keys can be limited to allowed origins. Stadia uses domain auth with no key at all. CARTO restriction is **unverified**.

## Open questions for the user

1. **Arrows over the whole lake, or Canadian waters only?** ECCC's Area polygons stop at the border. Option (a): clip arrows to the Natural Earth whole-lake outline and use the ECCC polygons only for hover and click, which matches today's look. Option (b): show arrows only where the forecast applies, which is more honest but leaves the US half of the lake empty.
2. **Alternative style:** OpenFreeMap Dark, Bright or Liberty? Or a self-hosted Protomaps "grayscale"?
3. **Wrapper or not:** use `@vis.gl/react-maplibre`, or a small hand-written `useEffect` wrapper for one map? It's a small dependency, but one more thing to update.
4. **Self-host now or later:** start on OpenFreeMap's public instance and self-host PMTiles only if it becomes unreliable? Recommended: later.
5. **Depiction:** use `coarse` for the Area shapes? Confirm the look once rendered.
6. **Attribution placement:** where to show "Data Source: Environment and Climate Change Canada" plus the OpenStreetMap/OpenFreeMap credit.
