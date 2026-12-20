from datetime import UTC, datetime, timedelta
from typing import Any

from weather_tracker.models import FeedCheck
from weather_tracker.tests.endpoints.helpers import (
    EASTERN_EXTENDED,
    EASTERN_FORECAST,
    FEED_UPDATED,
    LATER_FEED_UPDATED,
    LATER_PUBLISHED,
    WeatherEndpointTestCase,
    feed,
)

MORNING = datetime(2026, 6, 16, 14, 30, tzinfo=UTC)
EVENING = datetime(2026, 6, 16, 20, 30, tzinfo=UTC)
GALE = ("GALE WARNING IN EFFECT, Eastern Lake Superior", "")
EVENING_FORECAST = (
    "Forecast for Tonight - Eastern Lake Superior",
    "Wind north 25 knots.",
    LATER_PUBLISHED,
)


class TestPastConditions(WeatherEndpointTestCase):
    """A morning feed with a gale warning, then an evening feed without it."""

    def setUp(self) -> None:
        self.scrape_at(MORNING, feed(EASTERN_FORECAST, EASTERN_EXTENDED, GALE))
        self.scrape_at(
            EVENING,
            feed(EVENING_FORECAST, EASTERN_EXTENDED, updated=LATER_FEED_UPDATED),
        )

    def report(self, at: datetime) -> dict[str, Any]:
        response = self.client.get("/daily-conditions/", {"at": at.isoformat()})
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_between_feeds__shows_the_whole_earlier_feed(self) -> None:
        report = self.report(EVENING - timedelta(minutes=10))

        _, eastern = report["daily_conditions"]
        self.assertEqual(eastern["wind"]["from_direction"], "south")
        self.assertEqual([w["name"] for w in eastern["warnings"]], ["Gale warning"])
        self.assertEqual([d["day"] for d in eastern["outlook"]], ["Friday"])
        self.assertEqual(report["updated_at"], FEED_UPDATED)

    def test_after_the_later_feed__shows_only_what_was_in_it(self) -> None:
        report = self.report(EVENING + timedelta(minutes=10))

        _, eastern = report["daily_conditions"]
        self.assertEqual(eastern["wind"]["from_direction"], "north")
        self.assertEqual(eastern["warnings"], [])
        self.assertEqual([d["day"] for d in eastern["outlook"]], ["Friday"])
        self.assertEqual(report["updated_at"], LATER_FEED_UPDATED)

    def test_freshness__is_judged_at_that_moment(self) -> None:
        fresh = self.report(MORNING + timedelta(hours=2))
        stale = self.report(MORNING + timedelta(hours=3))

        self.assertFalse(fresh["stale"])
        self.assertTrue(stale["stale"])
        self.assertEqual(stale["checked_at"], "2026-06-16T14:30:00Z")

    def test_before_check_history__finds_the_feed_but_not_its_freshness(self) -> None:
        FeedCheck.objects.all().delete()

        report = self.report(EVENING - timedelta(minutes=10))

        _, eastern = report["daily_conditions"]
        self.assertEqual(eastern["wind"]["from_direction"], "south")
        self.assertEqual([w["name"] for w in eastern["warnings"]], ["Gale warning"])
        self.assertIsNone(report["checked_at"])
        self.assertIsNone(report["stale"])

    def test_before_the_first_feed__every_region_is_unknown(self) -> None:
        report = self.report(MORNING - timedelta(days=1))

        states = [c["wind"]["state"] for c in report["daily_conditions"]]
        self.assertEqual(states, ["unknown", "unknown"])
        self.assertIsNone(report["updated_at"])
