# Lake Weather Tracker

![Tests](https://github.com/Sanpele/lake-weather-tracker/actions/workflows/tests.yml/badge.svg)

Shows today's marine weather for the Great Lakes on a map: wind, waves, visibility and warnings for each region. It reads Environment Canada's marine forecasts, and shows only Lake Superior for now, though it can save other lakes' Feeds too. You can also look back at the forecasts for earlier days.

App: https://lake-weather-tracker.vercel.app/

A portfolio project, still a little rough around the edges.

## How it fits together

```
Environment Canada            backend (Django, PythonAnywhere)            frontend (React, Vercel)
marine feed (XML)  ──────►  POST /scrape/       saves new Bulletins
                            GET  /daily-conditions/  ───────────────────►  map and panels
```

- **The scrape:** a scheduled task on PythonAnywhere runs `backend/scripts/scrape.sh` every 30 minutes. The script calls `POST /scrape/`, which reads each Feed listed in `backend/weather_tracker/feed/feeds.py` and saves each new Bulletin.
- **Daily conditions:** the frontend calls `GET /daily-conditions/` for what each region's current Bulletins say. With `?at=<ISO time>`, it gets the Past conditions for an earlier date instead.
- **Interesting weather:** `GET /interesting-weather/` lists the saved forecasts with the strongest wind and highest waves. Each has the moment to ask `/daily-conditions/` for to see it.
- **The backend's three parts:**
  - `feed/` fetches, parses and stores the feed.
  - `interpretation/` reads what a Bulletin says, with no Django or XML.
  - `api/` serves the site.

`GLOSSARY.md` defines the terms used throughout, such as Bulletin, Conditions and Current.

## Running it locally

### Backend

Needs Python 3.13. From `backend/`:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cat > .env <<'EOF'
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
EOF
python manage.py migrate
python manage.py runserver
```

To fill the database, set `SCRAPE_TOKEN=<any value>` in `.env`, restart the server, then scrape:

```bash
curl -X POST -H "Authorization: Bearer <same value>" http://localhost:8000/scrape/
```

### Frontend

Needs Node 22, as CI uses. From `frontend/`:

```bash
npm install
npm run dev
```

It expects the backend at `http://localhost:8000`. Set `VITE_API_URL` in `frontend/.env` to use another address.

## Testing

- **Backend,** from `backend/`: `tox`, or `pytest` in an activated environment. Lint with `ruff check .` and `ruff format --check .`.
- **Frontend,** from `frontend/`: `npm test`. Lint with `npm run lint`.

GitHub Actions runs all of these on every pull request.

## Docs

- `docs/deploy.md`: deploying the backend to PythonAnywhere, the hook, the WSGI file and `.env`
- `docs/deploy-backups.md`: the database backup taken on each deploy, and restoring one
- `docs/scheduled-scrape.md`: the scheduled scrape and its Healthchecks.io monitoring
- `docs/revisit-later.md`: decisions deliberately left for later
- `docs/adr/`: architecture decisions
- `GLOSSARY.md`: the project's terms
