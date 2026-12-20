from datetime import UTC, datetime, timedelta
from typing import Any

from weather_tracker.models import Bulletin, FeedCheck
from weather_tracker.tests.endpoints.helpers import (
    EASTERN_EXTENDED,
    EASTERN_FORECAST,
    LATER_PUBLISHED,
    WeatherEndpointTestCase,
    feed,
)

MORNING = datetime(2026, 6, 16, 14, 30, tzinfo=UTC)
HALF_HOUR = timedelta(minutes=30)
# Two of Environment Canada's servers, giving the same feed different times
EARLIER, LATER = "2026-06-16T14:27:19Z", "2026-06-16T14:27:35Z"
GALE = ("GALE WARNING IN EFFECT, Eastern Lake Superior", "")


class TestDisagreeingFeedTimes(WeatherEndpointTestCase):
    def scrape_in_turn(self, *feed_times: str) -> None:
        Bulletin.objects.all().delete()
        FeedCheck.objects.all().delete()
        for index, updated in enumerate(feed_times):
            self.scrape_at(
                MORNING + index * HALF_HOUR,
                feed(EASTERN_FORECAST, EASTERN_EXTENDED, GALE, updated=updated),
            )

    def eastern_at(self, moment: datetime) -> dict[str, Any]:
        report = self.client.get(
            "/daily-conditions/", {"at": moment.isoformat()}
        ).json()
        return report["daily_conditions"][1]

    def assert_whole_feed(self, eastern: dict[str, Any]) -> None:
        self.assertEqual(eastern["wind"]["from_direction"], "south")
        self.assertEqual(len(eastern["outlook"]), 1)
        self.assertEqual(len(eastern["warnings"]), 1)

    def test_every_moment__shows_the_whole_feed_in_either_order(self) -> None:
        for times in (
            (EARLIER, LATER, EARLIER),
            (LATER, EARLIER, LATER),
            (LATER, EARLIER, EARLIER),
        ):
            self.scrape_in_turn(*times)
            for index in range(len(times)):
                with self.subTest(times=times, after_scrape=index):
                    moment = MORNING + index * HALF_HOUR + timedelta(minutes=1)
                    self.assert_whole_feed(self.eastern_at(moment))

    def test_last_seen_time__never_moves_backwards(self) -> None:
        self.scrape_in_turn(LATER, EARLIER)

        last_seen = set(Bulletin.objects.values_list("last_seen_at", flat=True))
        self.assertEqual(last_seen, {datetime.fromisoformat(LATER)})

    def test_bulletins_already_saved_with_an_earlier_last_seen__are_shown(self) -> None:
        self.scrape_in_turn(LATER)
        Bulletin.objects.update(last_seen_at=datetime.fromisoformat(EARLIER))
        FeedCheck.objects.all().delete()

        self.assert_whole_feed(self.eastern_at(MORNING + timedelta(hours=1)))

    def test_warning_that_left_the_feed__stays_gone(self) -> None:
        self.scrape_in_turn(LATER, EARLIER)
        evening = MORNING + timedelta(hours=8)
        for index, updated in enumerate(
            ("2026-06-16T22:27:35Z", "2026-06-16T22:27:19Z")
        ):
            forecast = (*EASTERN_FORECAST, LATER_PUBLISHED)
            self.scrape_at(
                evening + index * HALF_HOUR,
                feed(forecast, EASTERN_EXTENDED, updated=updated),
            )

        self.assertEqual(self.eastern_at(evening + timedelta(hours=2))["warnings"], [])
        live = self.daily_conditions()[1]
        self.assertEqual(live["warnings"], [])
        self.assertEqual(len(live["outlook"]), 1)

    def test_old_feed_from_a_lagging_server__does_not_replace_the_newer_one(
        self,
    ) -> None:
        self.scrape_in_turn("2026-06-16T08:00:00Z")
        north = (EASTERN_FORECAST[0], "Wind north 25 knots.", LATER_PUBLISHED)
        self.scrape_at(MORNING, feed(north, EASTERN_EXTENDED, updated=LATER))
        self.scrape_at(
            MORNING + HALF_HOUR,
            feed(EASTERN_FORECAST, EASTERN_EXTENDED, updated="2026-06-16T08:00:00Z"),
        )

        for eastern in (
            self.eastern_at(MORNING + 2 * HALF_HOUR),
            self.daily_conditions()[1],
        ):
            self.assertEqual(eastern["wind"]["from_direction"], "north")
            self.assertEqual(len(eastern["outlook"]), 1)
