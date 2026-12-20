import logging
from datetime import datetime, timedelta

from django.db import transaction
from django.db.models import Max, Min, Value
from django.db.models.functions import Greatest
from django.utils import timezone

from weather_tracker.models import Bulletin, FeedCheck

# Environment Canada's servers give the same feed update times some seconds apart
SAME_FEED = timedelta(minutes=2)


class BulletinManager:
    def __init__(self) -> None:
        self.logger = logging.getLogger()

    def save_list(self, bulletins: list[Bulletin]) -> tuple[int, int]:
        """Save each Bulletin not already stored. Returns (saved, already_saved)."""
        saved = 0
        with transaction.atomic():
            for bulletin in bulletins:
                already_stored = Bulletin.objects.filter(
                    region=bulletin.region,
                    report_type=bulletin.report_type,
                    warning_status=bulletin.warning_status,
                    published_time=bulletin.published_time,
                ).update(
                    last_seen_at=Greatest("last_seen_at", Value(bulletin.last_seen_at))
                )
                if not already_stored:
                    bulletin.save()
                    saved += 1
        return saved, len(bulletins) - saved

    def record_feed_check(self, feed_updated_at: datetime) -> None:
        """Note that the feed was just read and saved successfully."""
        FeedCheck.objects.create(
            checked_at=timezone.now(), feed_updated_at=feed_updated_at
        )

    def last_feed_check(self) -> datetime | None:
        return FeedCheck.objects.aggregate(newest=Max("checked_at"))["newest"]

    def current_bulletins(self) -> list[Bulletin]:
        """The Bulletins in the newest feed we read."""
        newest_feed = Bulletin.objects.aggregate(newest=Max("last_seen_at"))["newest"]
        return self.bulletins_in_feed(newest_feed) if newest_feed else []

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
            Bulletin.objects.filter(**{f"{field}__lte": moment}).aggregate(
                newest=Max(field)
            )["newest"]
            for field in ("first_seen_at", "last_seen_at")
        ]
        return max((f for f in feeds if f), default=None), None

    def bulletins_in_feed(self, feed_updated_at: datetime) -> list[Bulletin]:
        """The Bulletins that were in the feed with this update time, oldest first."""
        return list(
            Bulletin.objects.filter(
                first_seen_at__lte=feed_updated_at,
                last_seen_at__gte=feed_updated_at - SAME_FEED,
            ).order_by("published_time")
        )

    def first_feed(self) -> datetime | None:
        """Update time of the oldest feed we have Bulletins from."""
        return Bulletin.objects.aggregate(oldest=Min("first_seen_at"))["oldest"]
