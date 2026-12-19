import logging
from datetime import datetime

from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from weather_tracker.models import FeedCheck, WeatherReport


class WeatherReportManager:
    def __init__(self) -> None:
        self.logger = logging.getLogger()

    def save_list(self, weather_report_list: list[WeatherReport]) -> tuple[int, int]:
        """Save each Bulletin not already stored. Returns (saved, already_saved)."""
        saved = 0
        with transaction.atomic():
            for report in weather_report_list:
                already_stored = WeatherReport.objects.filter(
                    region=report.region,
                    report_type=report.report_type,
                    warning_status=report.warning_status,
                    published_time=report.published_time,
                ).update(last_seen_at=report.last_seen_at)
                if not already_stored:
                    report.save()
                    saved += 1
        return saved, len(weather_report_list) - saved

    def record_feed_check(self, feed_updated_at: datetime) -> None:
        """Note that the feed was just read and saved successfully."""
        FeedCheck.objects.create(
            checked_at=timezone.now(), feed_updated_at=feed_updated_at
        )

    def last_feed_check(self) -> datetime | None:
        return FeedCheck.objects.aggregate(newest=Max("checked_at"))["newest"]

    def get_latest_weather_reports(self) -> list[WeatherReport]:
        """The Bulletins in the newest feed we read."""
        newest_feed = WeatherReport.objects.aggregate(newest=Max("last_seen_at"))[
            "newest"
        ]
        return list(WeatherReport.objects.filter(last_seen_at=newest_feed))
