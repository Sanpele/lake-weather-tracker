from datetime import UTC, datetime

from weather_tracker.feed.feeds import Feed
from weather_tracker.interpretation.bulletins import (
    Conditions,
    ForecastConditions,
    WarningConditions,
    WaveConditions,
    WindState,
    interpret_bulletin,
)
from weather_tracker.interpretation.steps import peak_wind, read_wind_steps
from weather_tracker.models import Bulletin, Category


def stored_fields(conditions: Conditions) -> dict:
    """The Bulletin fields that come from a Bulletin's Conditions."""
    fields = {
        "area": conditions.area,
        "report_type": conditions.report_type.value,
        "warning_status": "",
        "wind_state": WindState.UNKNOWN.value,
        "wind_direction": None,
        "wind_speed_knots": None,
        "peak_wind_speed_knots": None,
        "peak_wind_direction": None,
        "peak_wind_when": "",
        "peak_wave_height_m": None,
        "visibility_text": None,
    }
    if isinstance(conditions, ForecastConditions):
        fields["wind_state"] = conditions.wind.state.value
        fields["wind_direction"] = conditions.wind.direction
        fields["wind_speed_knots"] = conditions.wind.speed_knots
        fields["visibility_text"] = conditions.visibility
        if peak := peak_wind(read_wind_steps(conditions.body)):
            fields["peak_wind_speed_knots"] = peak.speed_knots
            fields["peak_wind_direction"] = peak.direction
            fields["peak_wind_when"] = peak.when[:100]

    elif isinstance(conditions, WaveConditions):
        fields["peak_wave_height_m"] = conditions.peak_wave_height_m
    elif isinstance(conditions, WarningConditions):
        fields["warning_status"] = conditions.warning_status.value
    return fields


class MarineXmlAPIParser:
    """Reads one Feed's XML into its Bulletins."""

    def __init__(self, feed: Feed) -> None:
        self.feed = feed

    # An entry with no content parses to None
    def parse(self, raw_data: dict) -> list[Bulletin | None]:

        bulletins = self.parse_feed(raw_data)

        return bulletins

    def parse_feed(self, raw_feed: dict) -> list[Bulletin | None]:
        main_data = raw_feed.get("feed") or {}
        entry_list = main_data.get("entry", [])
        if isinstance(entry_list, dict):  # xmltodict gives a lone entry unwrapped
            entry_list = [entry_list]

        bulletins = [
            self.parse_entry(
                main_data,
                entry,
            )
            for entry in entry_list
        ]

        return bulletins

    def parse_entry(self, main_data: dict, entry_dict: dict) -> Bulletin | None:
        if not main_data or not entry_dict:
            return None

        # The feed's update time: when we first saw this Bulletin in it
        feed_updated = main_data.get("updated")
        seen_at = datetime.strptime(feed_updated, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=UTC
        )
        title = entry_dict.get("title", "")
        # The feed calls a Bulletin's text its summary
        text = entry_dict.get("summary", {}).get("#text", "")

        return Bulletin(
            feed=self.feed.code,
            title=title,
            date=seen_at.date(),
            published_time=entry_dict.get("published"),
            first_seen_at=seen_at,
            last_seen_at=seen_at,
            category=Category.MARINE,
            text=text,
            link=entry_dict.get("link", {}).get("@href"),  # webpage link,
            weather_canada_id=entry_dict.get("id"),
            **stored_fields(interpret_bulletin(title, text)),
        )
