import logging
from datetime import datetime, timedelta

from django.db import transaction
from django.db.models import Max, Min, Value
from django.db.models.functions import Greatest
from django.utils import timezone

from weather_tracker.models import FeedCheck, WeatherReport

# Environment Canada's servers give the same feed update times some seconds apart
SAME_FEED = timedelta(minutes=2)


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
                ).update(
                    last_seen_at=Greatest("last_seen_at", Value(report.last_seen_at))
                )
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
        return self.get_reports_in_feed(newest_feed) if newest_feed else []

    def feed_read_by(self, moment: datetime) -> tuple[datetime | None, datetime | None]:
        """The newest feed we had read by a moment, as (its update time, checked at).

        Before we kept every feed check, the feed is worked out from the stored
        Bulletins, and when it was checked is unknown.
        """
        # The last check may have read a server that was behind, so take the newest
        checks = FeedCheck.objects.filter(checked_at__lte=moment).aggregate(
            feed=Max("feed_updated_at"), checked_at=Max("checked_at")
        )
        if checks["feed"]:
            return checks["feed"], checks["checked_at"]

        feeds = [
            WeatherReport.objects.filter(**{f"{field}__lte": moment}).aggregate(
                newest=Max(field)
            )["newest"]
            for field in ("updated_time", "last_seen_at")
        ]
        return max((f for f in feeds if f), default=None), None

    def get_reports_in_feed(self, feed_updated_at: datetime) -> list[WeatherReport]:
        """The Bulletins that were in the feed with this update time, oldest first."""
        return list(
            WeatherReport.objects.filter(
                updated_time__lte=feed_updated_at,
                last_seen_at__gte=feed_updated_at - SAME_FEED,
            ).order_by("published_time")
        )

    def first_feed(self) -> datetime | None:
        """Update time of the oldest feed we have Bulletins from."""
        return WeatherReport.objects.aggregate(oldest=Min("updated_time"))["oldest"]
