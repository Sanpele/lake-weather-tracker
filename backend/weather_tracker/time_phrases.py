"""Place a Bulletin's time phrases, such as "late overnight" or "near noon
Monday", at an approximate time, so Steps from different Bulletins can be put
in order.

Phrases are placed from the Bulletin's issue time: "this evening" is the
evening of the day it was issued, "overnight" the night after it, and a
weekday the next such day on or after it. The times are only for ordering;
the phrases are always shown as Environment Canada words them.
"""

import re
from datetime import datetime, time, timedelta

_DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
# Hour of day for each part, plain and with early or late
_PARTS = {
    "morning": (9, 7, 11),
    "afternoon": (15, 13, 17),
    "evening": (20, 18, 22),
    "overnight": (26, 24.5, 28),  # the night after the day, past midnight
    "night": (26, 24.5, 28),
}
_PHRASE_RE = re.compile(
    rf"^(?:(?P<modifier>early|late)\s+)?"
    rf"(?:(?P<this>this|{'|'.join(_DAYS)})\s+)?"
    rf"(?P<part>{'|'.join(_PARTS)})$"
    rf"|^near\s+(?P<near>noon|midnight)(?:\s+(?P<near_day>{'|'.join(_DAYS)}))?$"
    rf"|^(?P<alone>tonight|today|after midnight|{'|'.join(_DAYS)})$",
    re.IGNORECASE,
)


def approximate_time(phrase: str, issued_at: datetime) -> datetime | None:
    """When a time phrase roughly means, or None if it isn't understood."""
    match = _PHRASE_RE.match(" ".join(phrase.split()))
    if not match:
        return None
    issue_day = datetime.combine(issued_at.date(), time(), issued_at.tzinfo)

    if part := match.group("part"):
        hours = _PARTS[part.lower()][
            ("", "early", "late").index((match.group("modifier") or "").lower())
        ]
        return _on(issue_day, match.group("this"), hours)
    if near := match.group("near"):
        return _on(
            issue_day, match.group("near_day"), 12 if near.lower() == "noon" else 24
        )

    alone = match.group("alone").lower()
    hours = {"tonight": 22, "today": 12, "after midnight": 25}.get(alone, 12)
    return _on(issue_day, alone if alone in _DAYS else None, hours)


def _on(issue_day: datetime, day: str | None, hours: float) -> datetime:
    if day and day.lower() in _DAYS:
        issue_day += timedelta(
            days=(_DAYS.index(day.lower()) - issue_day.weekday()) % 7
        )
    return issue_day + timedelta(hours=hours)
