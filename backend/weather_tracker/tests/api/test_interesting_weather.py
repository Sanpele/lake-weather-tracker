from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import patch

from weather_tracker.models import FeedCheck
from weather_tracker.tests.api.helpers import WeatherEndpointTestCase, feed

START = datetime(2026, 3, 1, 15, 0, 20, tzinfo=UTC)
EASTERN = "Eastern Lake Superior"
WESTERN = "Western Lake Superior"


class TestInterestingWeather(WeatherEndpointTestCase):
    def forecast(
        self, day: int, wind: str, waves: str = "", area: str = EASTERN, hour: int = 0
    ) -> None:
        """Scrape a feed with one Area's forecasts, some days after the start."""
        updated = START + timedelta(days=day, hours=hour)
        published = updated.strftime("%Y-%m-%dT%H:%M:%SZ")
        entries = [(f"Forecast for Today - {area}", wind, published)]
        if waves:
            entries.append((f"Waves for Today - {area}", waves, published))
        self.now = updated + timedelta(minutes=5)
        self.scrape_at(self.now, feed(*entries, updated=published))

    def interesting(self) -> dict[str, Any]:
        with patch("django.utils.timezone.now", return_value=self.now):
            response = self.client.get("/interesting-weather/")
        self.assertEqual(response.status_code, 200)
        return response.json()

    def values(self, name: str = "wind") -> list[float]:
        return [entry["value"] for entry in self.interesting()[name]]

    def assert_entries_show_their_value(self) -> None:
        weather = self.interesting()
        self.assertTrue(weather["wind"])
        for name in ("wind", "waves"):
            for entry in weather[name]:
                params = {} if entry["current"] else {"at": entry["at"]}
                with patch("django.utils.timezone.now", return_value=self.now):
                    page = self.client.get("/daily-conditions/", params).json()
                region = next(
                    r
                    for r in page["daily_conditions"]
                    if r["region"] == entry["region"]
                )
                wind = region["wind"]
                shown = {
                    "wind": (wind["peak"] or wind)["speed_knots"],
                    "waves": region["peak_wave_height_m"],
                }
                self.assertEqual(shown[name], entry["value"], entry)

    def test_every_entry__opens_on_the_value_it_promised(self) -> None:
        self.forecast(0, "Wind south 15 knots.", "Waves 1 metre.")
        self.forecast(0, "Wind south 40 knots.", "Waves 4 metres.", hour=6)
        self.forecast(0, "Wind south 10 knots.", "Waves 0.5 metres.", hour=12)
        self.forecast(
            10, "Wind west 15 knots increasing to west 45 this evening.", area=WESTERN
        )
        self.forecast(20, "Wind north 30 knots.", "Waves 3 metres.")

        self.assertEqual(self.values(), [45, 40, 30])
        self.assertEqual(self.values("waves"), [4, 3])
        self.assert_entries_show_their_value()

        FeedCheck.objects.all().delete()
        self.assertEqual(self.values(), [45, 40, 30])
        self.assert_entries_show_their_value()

    def test_a_peak_due_later__says_when(self) -> None:
        self.forecast(
            0, "Wind west 15 knots increasing to west 45 this evening.", area=WESTERN
        )

        [entry] = self.interesting()["wind"]
        self.assertEqual(entry["when"], "this evening")
        self.assertEqual(entry["region"]["name"], WESTERN)

    def test_forecasts_within_two_days__count_as_one_event(self) -> None:
        self.forecast(0, "Wind south 30 knots.")
        self.forecast(2, "Wind south 40 knots.")
        self.forecast(4, "Wind south 35 knots.")
        self.forecast(7, "Wind south 25 knots.")

        self.assertEqual(self.values(), [40, 25])

    def test_equal_peaks__prefer_the_stronger_opening_then_the_newest(self) -> None:
        self.forecast(0, "Wind south 40 knots.")
        self.forecast(0, "Wind south 40 knots.", hour=6)
        self.forecast(1, "Wind south 15 knots increasing to south 40 this evening.")

        [entry] = self.interesting()["wind"]
        self.assertEqual(entry["at"], "2026-03-01T21:06:00Z")
        self.assertEqual(entry["when"], "")

    def test_only_the_forecast_still_showing__is_current(self) -> None:
        self.forecast(0, "Wind south 40 knots.")
        self.forecast(10, "Wind south 30 knots.")

        entries = self.interesting()["wind"]
        self.assertEqual([entry["current"] for entry in entries], [False, True])

    def test_long_history__keeps_five_entries(self) -> None:
        for index in range(7):
            self.forecast(index * 5, f"Wind south {15 + index * 5} knots.")

        self.assertEqual(self.values(), [45, 40, 35, 30, 25])

    def test_nothing_saved__gives_empty_lists(self) -> None:
        self.now = START

        weather = self.interesting()
        self.assertEqual((weather["wind"], weather["waves"]), ([], []))
