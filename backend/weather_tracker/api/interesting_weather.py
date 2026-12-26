"""The saved forecasts worth looking back at: strongest Peak wind, highest waves.

Each entry's value is read from the conditions the page shows at its moment, so
opening an entry always shows the value it promised.
at is a moment the forecast was showing. current is whether it still is, in
which case today's page shows it too.
"""

from collections.abc import Callable
from datetime import datetime, timedelta

from weather_tracker.api.daily_conditions import (
    CALENDAR_TIME_ZONE,
    SHOWN_FEED,
    read_current_conditions,
    read_past_conditions,
)
from weather_tracker.feed.store import BulletinManager
from weather_tracker.interpretation.bulletins import ReportType

ENTRIES = 5
# Forecasts this close to a bigger one are part of the same event
SAME_EVENT = timedelta(days=2)


def find_interesting_weather(manager: BulletinManager, now: datetime) -> dict:
    today = read_current_conditions(manager, now)
    current_ids = {bulletin.id for bulletin in manager.current_bulletins()}

    def entries(
        report_type: ReportType, ranked_by: list[str], read: Callable[[dict], dict]
    ) -> list[dict]:
        """The biggest forecasts by the first field, one per event, biggest first.

        Ties go to the bigger second field, if any, then to the newest forecast.
        """
        rows = manager.bulletins.filter(
            report_type=report_type, **{f"{ranked_by[0]}__isnull": False}
        ).values_list("id", "area", "first_seen_at", *ranked_by)
        ranked = sorted(
            rows, key=lambda row: (*(v or 0 for v in row[3:]), row[2]), reverse=True
        )

        found: list[dict] = []
        days = []
        for bulletin_id, area, first_seen_at, value, *_ in ranked:
            day = first_seen_at.astimezone(CALENDAR_TIME_ZONE).date()
            if any(abs(day - other) <= SAME_EVENT for other in days):
                continue
            at = manager.showing_from(first_seen_at)
            shown_now = bulletin_id in current_ids and _region_showing(
                today, area, value, read
            )
            shown = shown_now or _region_showing(
                read_past_conditions(manager, at), area, value, read
            )
            # Another Bulletin was shown instead, such as an Area's own over a Whole-lake one
            if not shown:
                continue
            found.append({**shown, "at": at, "current": bool(shown_now)})
            days.append(day)
            if len(found) == ENTRIES:
                break
        return found

    return {
        "wind": entries(
            ReportType.DETAILED,
            ["peak_wind_speed_knots", "wind_speed_knots"],
            _shown_wind,
        ),
        "waves": entries(
            ReportType.WAVES,
            ["peak_wave_height_m"],
            lambda region: {"value": region["peak_wave_height_m"], "when": ""},
        ),
    }


def _shown_wind(region: dict) -> dict:
    """The strongest wind a region shows, and when it's due if that's later."""
    wind = region["wind"]
    peak = wind["peak"] or {"speed_knots": wind["speed_knots"], "when": ""}
    return {"value": peak["speed_knots"], "when": peak["when"]}


def _region_showing(
    conditions: dict, area: str, value: float, read: Callable[[dict], dict]
) -> dict | None:
    """What the area's region shows, if it's this value."""
    for region in conditions["daily_conditions"]:
        shown = read(region)
        if area in (region["region"]["name"], SHOWN_FEED.name) and (
            shown["value"] == value
        ):
            return {"region": region["region"], **shown}
    return None
