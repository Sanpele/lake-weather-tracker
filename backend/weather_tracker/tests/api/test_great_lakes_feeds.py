from collections import Counter
from pathlib import Path
from typing import Any
from unittest.mock import patch

from weather_tracker.feed.feeds import FEEDS, LAKE_SUPERIOR
from weather_tracker.models import Bulletin, FeedCheck
from weather_tracker.tests.api.helpers import GET_REQUEST, WeatherEndpointTestCase
from weather_tracker.tests.testing_mocks import valid_weather_api_response

# Captured from Environment Canada on 23 December 2026, during gale warnings
REAL_FEEDS = Path(__file__).parent.parent / "feed" / "real_feeds"

AREAS = {
    "08200": ("Eastern Lake Ontario", "Western Lake Ontario"),
    "07500": ("Eastern Lake Erie", "Western Lake Erie"),
    "07600": ("Northern Lake Huron", "Southern Lake Huron"),
    "05500": ("Northern Georgian Bay", "Southern Georgian Bay"),
}
REPORT_TYPES = {"GALE_WARNING": 1, "detailed": 1, "waves": 1, "extended": 1}


class TestGreatLakesFeeds(WeatherEndpointTestCase):
    def scrape_every_feed(self) -> dict[str, Any]:
        by_url = {
            feed.url: (REAL_FEEDS / f"{feed.code}.xml").read_text()
            for feed in FEEDS
            if feed != LAKE_SUPERIOR
        }
        by_url[LAKE_SUPERIOR.url] = valid_weather_api_response
        with (
            patch("weather_tracker.api.views.FEEDS", FEEDS),
            patch(GET_REQUEST, side_effect=lambda url: by_url[url]),
        ):
            response = self.scrape()
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_feed_list__is_superior_and_the_four_great_lakes_feeds(self) -> None:
        self.assertEqual([feed.code for feed in FEEDS], ["08500", *AREAS])

    def test_every_feed__is_read_and_checked(self) -> None:
        result = self.scrape_every_feed()

        self.assertEqual(
            {f["feed"]: f["saved"] for f in result["feeds"]},
            {"08500": 6, "08200": 8, "07500": 8, "07600": 8, "05500": 8},
        )
        self.assertEqual(
            Counter(FeedCheck.objects.values_list("feed", flat=True)),
            Counter({feed.code: 1 for feed in FEEDS}),
        )

    def test_each_area__has_its_warning_forecast_waves_and_outlook(self) -> None:
        self.scrape_every_feed()

        for code, areas in AREAS.items():
            for area in areas:
                with self.subTest(area=area):
                    bulletins = Bulletin.objects.filter(feed=code, area=area)
                    self.assertEqual(
                        Counter(bulletins.values_list("report_type", flat=True)),
                        REPORT_TYPES,
                    )
                    warning = bulletins.get(report_type="GALE_WARNING")
                    self.assertEqual(warning.warning_status, "in_effect")

    def test_forecasts_and_waves__are_read_like_superiors(self) -> None:
        self.scrape_every_feed()

        for code in AREAS:
            for forecast in Bulletin.objects.filter(feed=code, report_type="detailed"):
                with self.subTest(forecast=forecast.area):
                    self.assertEqual(forecast.wind_state, "reported")
                    self.assertEqual(forecast.wind_direction, "southeast")
                    self.assertGreater(
                        forecast.peak_wind_speed_knots, forecast.wind_speed_knots
                    )
            for waves in Bulletin.objects.filter(feed=code, report_type="waves"):
                with self.subTest(waves=waves.area):
                    self.assertGreaterEqual(waves.peak_wave_height_m, 3.0)

    def test_northern_lake_huron__matches_its_bulletin_text(self) -> None:
        self.scrape_every_feed()
        huron = Bulletin.objects.filter(feed="07600", area="Northern Lake Huron")

        # "Wind southeast 25 knots increasing to south 35 late overnight then
        # veering to southwest 40 early Thursday morning."
        forecast = huron.get(report_type="detailed")
        self.assertEqual(forecast.wind_speed_knots, 25.0)
        self.assertEqual(forecast.peak_wind_speed_knots, 40.0)
        self.assertEqual(forecast.peak_wind_direction, "southwest")
        # "Waves 2 metres building to ... 3 to 5 Thursday afternoon."
        self.assertEqual(huron.get(report_type="waves").peak_wave_height_m, 5.0)

    def test_superiors_conditions__are_unchanged_by_the_other_feeds(self) -> None:
        self.scrape_every_feed()

        western, eastern = self.daily_conditions()

        self.assertEqual(western["region"]["id"], "western_lake_superior")
        self.assertEqual(eastern["wind"]["from_direction"], "south")
        self.assertEqual(eastern["warnings"], [])
