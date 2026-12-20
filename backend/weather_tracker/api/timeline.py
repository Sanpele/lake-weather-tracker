"""Merge a region's wind and wave Steps into one list in time order.

The Opening wind and opening waves come first. Each later Step is placed at
the approximate time its phrase means (see time_phrases), and wind and wave
Steps with the same phrase share an entry. Steps for part of the region
("except") are left out, and so is a Step whose time phrase can't be placed,
which is logged; the forecast text still shows both.
"""

from dataclasses import dataclass, field
from datetime import datetime

import structlog

from weather_tracker.interpretation.steps import WaveStep, WindStep
from weather_tracker.interpretation.time_phrases import approximate_time

logger = structlog.get_logger(__name__)


@dataclass
class TimelineEntry:
    when: str
    wind: WindStep | None = None
    waves: WaveStep | None = None
    at: datetime | None = field(default=None, compare=False)


def build_timeline(
    wind: tuple[WindStep, ...],
    wind_issued_at: datetime | None,
    waves: tuple[WaveStep, ...],
    waves_issued_at: datetime | None,
) -> list[TimelineEntry]:
    opening = TimelineEntry("")
    later: dict[tuple[datetime, str], TimelineEntry] = {}

    for kind, steps, issued_at in (
        ("wind", wind, wind_issued_at),
        ("waves", waves, waves_issued_at),
    ):
        for index, step in enumerate(steps):
            if step.exception:
                continue
            if index == 0:
                setattr(opening, kind, step)
                continue
            at = approximate_time(step.when, issued_at) if issued_at else None
            if at is None:
                logger.warning(
                    "Could not place a Step in time", kind=kind, when=step.when
                )
                continue
            entry = later.setdefault((at, step.when), TimelineEntry(step.when, at=at))
            setattr(entry, kind, step)

    entries = [] if opening.wind is None and opening.waves is None else [opening]
    return entries + sorted(later.values(), key=lambda e: e.at)
