import re
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import patch

from django.db import OperationalError
from django.http import HttpResponse

from weather_tracker.feed.feeds import LAKE_SUPERIOR, Feed
from weather_tracker.feed.store import BulletinManager
from weather_tracker.models import Bulletin, FeedCheck
from weather_tracker.tests.api.helpers import (
    EASTERN_FORECAST,
    FEED_UPDATED,
    GET_REQUEST,
    LATER_FEED_UPDATED,
    WeatherEndpointTestCase,
    feed,
)

LAKE_ONTARIO = Feed("08200", "Lake Ontario")
ONTARIO_FORECAST = ("Forecast for Today - Eastern Lake Ontario", "Wind north 30 knots.")
SCRAPED_AT = datetime(2026, 6, 16, 15, 0, tzinfo=UTC)


class TestSeveralFeeds(WeatherEndpointTestCase):
    @contextmanager
    def serving(self, xml_by_feed: dict[Feed, str | None]) -> Iterator[None]:
        """Scrape Superior and Ontario, each answering with its XML or failing."""
        by_url = {f.url: xml for f, xml in xml_by_feed.items()}
        with (
            patch("weather_tracker.api.views.FEEDS", tuple(xml_by_feed)),
            patch(GET_REQUEST, side_effect=lambda url: by_url[url]),
        ):
            yield

    def scrape_feeds(
        self, xml_by_feed: dict[Feed, str | None], at: datetime = SCRAPED_AT
    ) -> HttpResponse:
        with (
            self.serving(xml_by_feed),
            patch("django.utils.timezone.now", return_value=at),
        ):
            return self.scrape()

    def report_at(self, moment: datetime) -> dict[str, Any]:
        with patch("django.utils.timezone.now", return_value=moment):
            return self.client.get("/daily-conditions/").json()

    def test_each_feed__is_saved_under_its_own_code(self) -> None:
        response = self.scrape_feeds(
            {
                LAKE_SUPERIOR: feed(EASTERN_FORECAST),
                LAKE_ONTARIO: feed(ONTARIO_FORECAST),
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["saved"], 2)
        self.assertEqual(
            sorted(Bulletin.objects.values_list("feed", "area")),
            [("08200", "Eastern Lake Ontario"), ("08500", "Eastern Lake Superior")],
        )
        self.assertEqual(
            sorted(FeedCheck.objects.values_list("feed", flat=True)), ["08200", "08500"]
        )

    def test_other_lakes_eastern_area__is_not_shown_as_superiors(self) -> None:
        self.scrape_feeds({LAKE_ONTARIO: feed(ONTARIO_FORECAST)})

        _, eastern = self.daily_conditions()

        self.assertEqual(eastern["region"]["id"], "eastern_lake_superior")
        self.assertEqual(eastern["wind"]["state"], "unknown")

    def test_same_time_and_type_in_two_feeds__are_both_saved(self) -> None:
        self.scrape_feeds(
            {
                LAKE_SUPERIOR: feed(("GALE WARNING IN EFFECT, Lake Superior", "")),
                LAKE_ONTARIO: feed(("GALE WARNING IN EFFECT, Lake Superior", "")),
            }
        )

        self.assertEqual(Bulletin.objects.count(), 2)

    def test_one_feed_failing__still_saves_the_others_but_fails_the_scrape(
        self,
    ) -> None:
        response = self.scrape_feeds(
            {LAKE_ONTARIO: None, LAKE_SUPERIOR: feed(EASTERN_FORECAST)}
        )

        self.assertEqual(response.status_code, 502)
        body = response.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["info"], "Could not read the Lake Ontario feed")
        self.assertEqual(
            [(f["feed"], f["success"]) for f in body["feeds"]],
            [("08200", False), ("08500", True)],
        )
        self.assertEqual(Bulletin.objects.get().feed, "08500")
        self.assertEqual(FeedCheck.objects.get().feed, "08500")

    def test_feed_that_cannot_be_parsed__still_saves_the_feeds_after_it(
        self,
    ) -> None:
        no_update_time = re.sub(r"<updated>.*?</updated>", "", feed(ONTARIO_FORECAST))

        response = self.scrape_feeds(
            {LAKE_ONTARIO: no_update_time, LAKE_SUPERIOR: feed(EASTERN_FORECAST)}
        )

        self.assertEqual(response.status_code, 502)
        self.assertEqual(
            response.json()["info"], "Could not read the Lake Ontario feed"
        )
        self.assertEqual(Bulletin.objects.get().feed, "08500")

    def test_one_feed_failing_to_save__keeps_none_of_its_read(self) -> None:
        real_save_list = BulletinManager.save_list

        def ontario_cannot_save(manager: BulletinManager, *args: Any) -> Any:
            if manager.feed == LAKE_ONTARIO.code:
                raise OperationalError
            return real_save_list(manager, *args)

        with patch.object(BulletinManager, "save_list", ontario_cannot_save):
            response = self.scrape_feeds(
                {
                    LAKE_SUPERIOR: feed(EASTERN_FORECAST),
                    LAKE_ONTARIO: feed(ONTARIO_FORECAST),
                }
            )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json()["info"], "Could not save the Lake Ontario feed"
        )
        self.assertEqual(
            list(FeedCheck.objects.values_list("feed", flat=True)), ["08500"]
        )

    def test_newer_read_of_another_feed__leaves_superiors_bulletins_current(
        self,
    ) -> None:
        self.scrape_feeds({LAKE_SUPERIOR: feed(EASTERN_FORECAST, updated=FEED_UPDATED)})
        self.scrape_feeds(
            {LAKE_ONTARIO: feed(ONTARIO_FORECAST, updated=LATER_FEED_UPDATED)}
        )

        _, eastern = self.daily_conditions()

        self.assertEqual(eastern["wind"]["from_direction"], "south")

    def test_last_checked__is_superiors_own(self) -> None:
        self.scrape_feeds({LAKE_SUPERIOR: feed(EASTERN_FORECAST)})
        later = SCRAPED_AT + timedelta(hours=3)
        self.scrape_feeds({LAKE_ONTARIO: feed(ONTARIO_FORECAST)}, at=later)

        report = self.report_at(later)

        self.assertEqual(report["checked_at"], "2026-06-16T15:00:00Z")
        self.assertTrue(report["stale"])
