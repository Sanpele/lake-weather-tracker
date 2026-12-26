from datetime import datetime, timedelta

from django.db import transaction
from django.db.models import Max, Min, Value
from django.db.models.functions import Greatest
from django.utils import timezone

from weather_tracker.models import Bulletin, FeedCheck

# Environment Canada's servers give the same feed update times some seconds apart
SAME_FEED = timedelta(minutes=2)


class BulletinManager:
    """The stored Bulletins and feed checks of one Feed."""

    def __init__(self, feed: str) -> None:
        self.feed = feed
        self.bulletins = Bulletin.objects.filter(feed=feed)
        self.checks = FeedCheck.objects.filter(feed=feed)

    def save_feed(
        self, bulletins: list[Bulletin], feed_updated_at: datetime
    ) -> tuple[int, int]:
        """Save a read of the Feed and note the check, all or nothing.

        Returns (saved, already_saved).
        """
        with transaction.atomic():
            counts = self.save_list(bulletins)
            self.record_feed_check(feed_updated_at)
        return counts

    def save_list(self, bulletins: list[Bulletin]) -> tuple[int, int]:
        """Save each Bulletin not already stored. Returns (saved, already_saved)."""
        saved = 0
        with transaction.atomic():
            for bulletin in bulletins:
                already_stored = self.bulletins.filter(
                    area=bulletin.area,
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
        """Note that the Feed was just read and saved successfully."""
        FeedCheck.objects.create(
            feed=self.feed, checked_at=timezone.now(), feed_updated_at=feed_updated_at
        )

    def last_feed_check(self) -> datetime | None:
        return self.checks.aggregate(newest=Max("checked_at"))["newest"]

    def current_bulletins(self) -> list[Bulletin]:
        """The Bulletins in the newest read of the Feed."""
        newest_feed = self.bulletins.aggregate(newest=Max("last_seen_at"))["newest"]
        return self.bulletins_in_feed(newest_feed) if newest_feed else []

    def feed_read_by(self, moment: datetime) -> tuple[datetime | None, datetime | None]:
        """The newest read of the Feed by a moment, as (its update time, checked at).

        Before we kept every feed check, the read is worked out from the stored
        Bulletins, and when it was checked is unknown.
        """
        # The last check may have read a server that was behind, so take the newest
        checks = self.checks.filter(checked_at__lte=moment).aggregate(
            feed=Max("feed_updated_at"), checked_at=Max("checked_at")
        )
        if checks["feed"]:
            return checks["feed"], checks["checked_at"]

        feeds = [
            self.bulletins.filter(**{f"{field}__lte": moment}).aggregate(
                newest=Max(field)
            )["newest"]
            for field in ("first_seen_at", "last_seen_at")
        ]
        return max((f for f in feeds if f), default=None), None

    def showing_from(self, first_seen_at: datetime) -> datetime:
        """The first whole minute feed_read_by finds the read that began at this time.

        That is when we checked the Feed or, before we kept every feed check, the
        Feed's own update time.
        """
        kept_since = self.checks.aggregate(oldest=Min("checked_at"))["oldest"]
        shown_at = first_seen_at
        if kept_since and first_seen_at >= kept_since:
            shown_at = (
                self.checks.filter(feed_updated_at__gte=first_seen_at).aggregate(
                    first=Min("checked_at")
                )["first"]
                or first_seen_at
            )
        whole_minute = shown_at.replace(second=0, microsecond=0)
        return whole_minute + timedelta(minutes=whole_minute != shown_at)

    def bulletins_in_feed(self, feed_updated_at: datetime) -> list[Bulletin]:
        """The Bulletins that were in the read with this update time, oldest first."""
        return list(
            self.bulletins.filter(
                first_seen_at__lte=feed_updated_at,
                last_seen_at__gte=feed_updated_at - SAME_FEED,
            ).order_by("published_time")
        )

    def first_feed(self) -> datetime | None:
        """Update time of the oldest read of the Feed we have Bulletins from."""
        return self.bulletins.aggregate(oldest=Min("first_seen_at"))["oldest"]
