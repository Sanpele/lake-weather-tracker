# Lake Weather Tracker frontend (React + Vite)

Shows each region's Daily conditions on a map of the lake, currently Lake Superior: wind, waves, visibility and warnings, from the backend's `/daily-conditions/`. A day picker shows Past conditions for earlier dates.

See the main README for how to run and test it.

## Project structure

```
src/
├── api/
│   └── weatherApi.js         # Calls /daily-conditions/
├── components/
│   ├── calendar/             # Day picker and the banner shown on past days
│   ├── map/                  # The lake map, wind arrows, and the label when arrows are missing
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

Set `VITE_API_URL` in `.env` for the backend's address (default: `http://localhost:8000`).
