"""What each region's daily conditions mean when they leave the backend.

Only Lake Superior is shown, so a region is one of its two Areas, keeping the
ids it had before Areas (ADR 0002). Every region is always present, western
first. A value the Bulletins did not give us is Unknown or null. A region
without its own forecast, wave or extended Bulletin uses the Whole-lake one of that type. Wind is named by the direction it blows from.
wind.peak is the Peak wind, given only when it's stronger than the Opening wind.
warnings are the region's Marine warnings that are in effect or a watch,
including Whole-lake ones, most urgent first. Ended warnings are left out.
forecast_text and wave_text are the region's Bulletin text, without its issue
line, and when it was issued, or null when the feed has no such Bulletin.
hazards are the forecast's weather and hazard sentences, each with the kinds
of hazard it mentions, in the order the forecast states them.
wave_steps are the wave Bulletin's Steps for the whole region, in order;
Steps for part of the region ("except") are left out.
outlook is the extended forecast's days, each with its wind Steps; a day whose
wind can't be read has its text and no Steps.
timeline is the wind and wave Steps merged in time order, the openings first;
entries sharing a time phrase hold both, and the phrases are as worded.
updated_at is when Environment Canada last changed the newest feed we read.
checked_at is when we last read and saved the feed, and decides whether the
conditions are stale.
at is the moment Past conditions are for, or null for the current ones. For Past
conditions, updated_at, checked_at and stale are as they were at that moment.
checked_at and stale are null for moments before we kept every feed check.
"""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from weather_tracker.api.timeline import build_timeline
from weather_tracker.feed.feeds import LAKE_SUPERIOR
from weather_tracker.feed.store import BulletinManager
from weather_tracker.interpretation.bulletins import (
    Conditions,
    ExtendedConditions,
    ReportType,
    WarningStatus,
    WindState,
    interpret_bulletin,
)
from weather_tracker.interpretation.hazards import read_hazards
from weather_tracker.interpretation.steps import (
    WaveStep,
    WindStep,
    read_wave_steps,
    read_wind_steps,
)
from weather_tracker.models import Bulletin

SHOWN_FEED = LAKE_SUPERIOR
CALENDAR_TIME_ZONE = ZoneInfo("America/Winnipeg")

STALE_AFTER = timedelta(hours=2)

# Most urgent first. Wind warnings by strength, then the other hazards.
_WARNING_ORDER = [
    ReportType.STORM_WARNING,
    ReportType.GALE_WARNING,
    ReportType.STRONG_WIND_WARNING,
    ReportType.SQUALL_WARNING,
    ReportType.FREEZING_SPRAY_WARNING,
    ReportType.ICE_PRESSURE_WARNING,
]
_SHOWN_STATUSES = [WarningStatus.IN_EFFECT, WarningStatus.WATCH]

# Each shown Area's region id, western first
_REGION_IDS = {
    "Western Lake Superior": "western_lake_superior",
    "Eastern Lake Superior": "eastern_lake_superior",
}


def read_current_conditions(manager: BulletinManager, now: datetime) -> dict:
    return build_daily_conditions(
        manager.current_bulletins(), manager.last_feed_check(), now
    )


def read_past_conditions(manager: BulletinManager, at: datetime) -> dict:
    feed_updated_at, checked_at = manager.feed_read_by(at)
    bulletins = manager.bulletins_in_feed(feed_updated_at) if feed_updated_at else []
    return build_past_conditions(bulletins, feed_updated_at, checked_at, at)


def build_daily_conditions(
    bulletins: list[Bulletin], checked_at: datetime | None, now: datetime
) -> dict:
    return {
        "at": None,
        "updated_at": max((r.last_seen_at for r in bulletins), default=None),
        "checked_at": checked_at,
        "stale": checked_at is None or now - checked_at > STALE_AFTER,
        "daily_conditions": [
            _region_conditions(area, region_id, bulletins)
            for area, region_id in _REGION_IDS.items()
        ],
    }


def build_past_conditions(
    bulletins: list[Bulletin],
    feed_updated_at: datetime | None,
    checked_at: datetime | None,
    at: datetime,
) -> dict:
    conditions = build_daily_conditions(bulletins, checked_at, at)
    return {
        **conditions,
        "at": at,
        # Bulletins may have stayed in later feeds, so last_seen_at can be after at
        "updated_at": feed_updated_at,
        "stale": conditions["stale"] if checked_at else None,
    }


def _region_conditions(area: str, region_id: str, bulletins: list[Bulletin]) -> dict:
    # An Area's own Bulletins win over Whole-lake ones
    by_type = {
        r.report_type: r
        for wanted in (SHOWN_FEED.name, area)
        for r in bulletins
        if r.area == wanted
    }
    forecast = by_type.get(ReportType.DETAILED)
    waves = by_type.get(ReportType.WAVES)
    # Each Bulletin is read once; display-only lists come from it (ADR 0001)
    forecast_read = _read(forecast)
    waves_read = _read(waves)
    extended_read = _read(by_type.get(ReportType.EXTENDED))
    wind_steps = read_wind_steps(forecast_read.body) if forecast_read else ()
    wave_steps = read_wave_steps(waves_read.body) if waves_read else ()

    return {
        "region": {"id": region_id, "name": area},
        "wind": {
            "state": forecast.wind_state if forecast else WindState.UNKNOWN.value,
            "from_direction": forecast.wind_direction if forecast else None,
            "speed_knots": forecast.wind_speed_knots if forecast else None,
            "peak": _rising_peak(forecast),
        },
        "peak_wave_height_m": waves.peak_wave_height_m if waves else None,
        "wave_steps": [_wave_step(s) for s in wave_steps if not s.exception],
        "visibility": forecast.visibility_text if forecast else None,
        "warnings": _active_warnings(area, bulletins),
        "hazards": _hazards(forecast_read),
        "forecast_text": _bulletin_text(forecast_read),
        "wave_text": _bulletin_text(waves_read),
        "outlook": _outlook(extended_read),
        "timeline": _timeline(forecast_read, wind_steps, waves_read, wave_steps),
    }


def _read(bulletin: Bulletin | None) -> Conditions | None:
    return interpret_bulletin(bulletin.title, bulletin.text) if bulletin else None


def _hazards(forecast: Conditions | None) -> list[dict]:
    if forecast is None:
        return []
    return [
        {"text": h.text, "kinds": list(h.kinds)} for h in read_hazards(forecast.body)
    ]


def _outlook(extended: Conditions | None) -> list[dict]:
    if not isinstance(extended, ExtendedConditions):
        return []
    return [
        {
            "day": day.day,
            "text": " ".join(day.wind.split()),
            "steps": [_wind_step(step) for step in read_wind_steps(day.wind)],
        }
        for day in extended.days
    ]


def _timeline(
    forecast: Conditions | None,
    wind_steps: tuple[WindStep, ...],
    waves: Conditions | None,
    wave_steps: tuple[WaveStep, ...],
) -> list[dict]:
    entries = build_timeline(
        wind_steps,
        forecast.issued_at if forecast else None,
        wave_steps,
        waves.issued_at if waves else None,
    )
    return [
        {
            "when": e.when,
            "wind": _wind_step(e.wind) if e.wind else None,
            "waves": _wave_step(e.waves) if e.waves else None,
        }
        for e in entries
    ]


def _wind_step(step: WindStep) -> dict:
    return {
        "when": step.when,
        "state": step.state.value,
        "from_direction": step.direction,
        "speed_knots": step.speed_knots,
    }


def _wave_step(step: WaveStep) -> dict:
    return {"when": step.when, "height_m": step.height_m, "or_less": step.or_less}


def _bulletin_text(conditions: Conditions | None) -> dict | None:
    if conditions is None:
        return None
    return {"text": conditions.body, "issued_at": conditions.issued_at}


def _active_warnings(area: str, bulletins: list[Bulletin]) -> list[dict]:
    active = [
        r
        for r in bulletins
        if r.report_type in _WARNING_ORDER
        and r.warning_status in _SHOWN_STATUSES
        and (r.area == area or SHOWN_FEED.is_whole_lake(r.area))
    ]
    # A watch is less urgent than any warning in effect
    active.sort(
        key=lambda r: (
            _SHOWN_STATUSES.index(r.warning_status),
            _WARNING_ORDER.index(r.report_type),
        )
    )
    return [_warning(r) for r in active]


def _warning(bulletin: Bulletin) -> dict:
    kind = ReportType(bulletin.report_type)
    level = "watch" if bulletin.warning_status == WarningStatus.WATCH else "warning"
    hazard = kind.value.removesuffix("_WARNING").replace("_", " ").capitalize()
    return {
        "kind": kind.value,
        "name": f"{hazard} {level}",
        "status": bulletin.warning_status,
        "whole_lake": SHOWN_FEED.is_whole_lake(bulletin.area),
        "link": bulletin.link,
    }


def _rising_peak(forecast: Bulletin | None) -> dict | None:
    if forecast is None or forecast.peak_wind_speed_knots is None:
        return None
    opening = forecast.wind_speed_knots
    if opening is not None and forecast.peak_wind_speed_knots <= opening:
        return None
    return {
        "from_direction": forecast.peak_wind_direction,
        "speed_knots": forecast.peak_wind_speed_knots,
        "when": forecast.peak_wind_when,
    }
