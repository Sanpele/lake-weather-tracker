# Store values we query; re-read display-only lists from the Bulletin

Status: accepted, 2026-12-15

## Context

Every Bulletin's original text is stored, and `reinterpret_bulletins` can rebuild what we read from it. Until now, everything read from a Bulletin has been stored as columns on `WeatherReport`: Opening wind, Peak wave height, visibility and Warning status.

Theme B (#52) reads much more from each Bulletin: Peak wind, hazard lines, three-day outlook days, wave timing and a timeline of Steps. Most of these are lists. Storing them would mean JSON columns or new tables, a migration for each change to their shape, and a backfill after every parser fix.

## Decision

- **Values someone would query or compare across days are stored as columns** and backfilled with `reinterpret_bulletins --apply`. Peak wind is the first; the calendar (#58) and forecasting (#71) will want it.
- **Lists that are only displayed are re-read from the stored Bulletin** when the response is built: hazard lines, outlook days, wave timing and timeline Steps. A region has at most a few current Bulletins, so reading them again per request is cheap.

## Consequences

- A fix to a display-only reader takes effect on the next request, with no migration or backfill.
- A display-only value that later needs querying, such as "days with thunderstorms", is promoted to a column then and backfilled from the stored text.
- The response builder imports the Bulletin readers, not just the model.
