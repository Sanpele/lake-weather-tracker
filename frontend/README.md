# Lake Weather Tracker frontend (React + Vite)

Shows each region's Daily conditions on a map of the lake, currently Lake Superior: wind, waves, visibility and warnings, from the backend's `/daily-conditions/`. A day picker shows Past conditions for earlier dates.

The home page shows Map v2: MapLibre GL on an OpenFreeMap basemap, with each Area's outline to hover and click. It loads only when shown, and browsers without WebGL2 get the classic SVG map instead. The classic map also has its own page at `/classic-map`.

See the main README for how to run and test it.

## Project structure

```
src/
├── api/
│   └── weatherApi.js         # Calls /daily-conditions/ and /interesting-weather/
├── components/
│   ├── calendar/             # Day picker, Interesting weather, and the banner shown on past days
│   ├── map/                  # The classic map, wind arrows, the label when arrows are missing,
│   │   │                     # and MapSection, which picks Map v2 or the classic map
│   │   └── v2/               # Map v2, its wind overlay, and areaOutlines.json
│   └── weather/              # Region panels, their "More" details, and the loading waves
├── constants/
│   └── config.js             # The backend's address
├── hooks/                    # Fetching conditions and choosing the day
├── pages/
│   └── HomePage.jsx
├── utils/                    # Turning the response into what's shown: wind, waves, warnings, timeline
├── App.jsx
├── main.jsx
└── *.css
```

Tests sit beside the code they test, as `*.test.js` or `*.test.jsx`.

`src/components/map/v2/areaOutlines.json` is built by `node scripts/build-area-outlines.mjs`, from Environment Canada's marine area outlines and Natural Earth's lake outlines. To add a lake, add its Areas and name at the top of the script and run it again.

Set `VITE_API_URL` in `.env` for the backend's address (default: `http://localhost:8000`).
