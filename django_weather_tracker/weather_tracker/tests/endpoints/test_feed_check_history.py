from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from weather_tracker.models import FeedCheck
from weather_tracker.tests.endpoints.helpers import (
    EASTERN_FORECAST,
    GET_REQUEST,
    LATER_FEED_UPDATED,
    WeatherEndpointTestCase,
    feed,
)

FIRST_CHECK = datetime(2026, 6, 16, 14, 30, tzinfo=UTC)
FEED_UPDATED_AT = datetime(2026, 6, 16, 14, 26, 57, tzinfo=UTC)
LATER_FEED_UPDATED_AT = datetime(2026, 6, 16, 20, 26, 57, tzinfo=UTC)


class TestFeedCheckHistory(WeatherEndpointTestCase):
    def scrape_at(self, moment: datetime, xml: str) -> None:
        with (
            patch("django.utils.timezone.now", return_value=moment),
            patch(GET_REQUEST, return_value=xml),
        ):
            self.scrape()

    def history(self) -> list[tuple[datetime, datetime]]:
        return list(
            FeedCheck.objects.order_by("checked_at").values_list(
                "checked_at", "feed_updated_at"
            )
        )

    def test_every_successful_scrape__is_kept_with_the_feeds_update_time(self) -> None:
        unchanged = FIRST_CHECK + timedelta(minutes=30)
        newer = FIRST_CHECK + timedelta(hours=6)

        self.scrape_at(FIRST_CHECK, feed(EASTERN_FORECAST))
        self.scrape_at(unchanged, feed(EASTERN_FORECAST))
        self.scrape_at(newer, feed(EASTERN_FORECAST, updated=LATER_FEED_UPDATED))

        self.assertEqual(
            self.history(),
            [
                (FIRST_CHECK, FEED_UPDATED_AT),
                (unchanged, FEED_UPDATED_AT),
                (newer, LATER_FEED_UPDATED_AT),
            ],
        )

    def test_failed_scrape__adds_nothing(self) -> None:
        self.scrape_at(FIRST_CHECK, "<html>down</html")

        self.assertEqual(self.history(), [])
