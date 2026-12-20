from weather_tracker.tests.endpoints.helpers import WeatherEndpointTestCase, feed

# Titles as Environment Canada worded them on 2026-09-18
FORECAST = (
    "Forecast for Tonight and Saturday. - Lake Superior",
    "Wind south 15 knots.",
)
WAVES = ("Waves for Tonight and Saturday. - Lake Superior", "Waves 1 metre.")
EXTENDED = ("Extended Forecast - Lake Superior", "Sunday: Wind west 20 knots.")


class TestWholeLakeForecasts(WeatherEndpointTestCase):
    def test_whole_lake_bulletins__are_shown_for_both_regions(self) -> None:
        self.ingest(feed(FORECAST, WAVES, EXTENDED))

        regions = self.daily_conditions()

        self.assertEqual(len(regions), 2)
        for conditions in regions:
            with self.subTest(region=conditions["region"]["id"]):
                self.assertEqual(conditions["wind"]["from_direction"], "south")
                self.assertEqual(conditions["peak_wave_height_m"], 1.0)
                self.assertEqual([d["day"] for d in conditions["outlook"]], ["Sunday"])
                self.assertEqual(
                    conditions["forecast_text"]["text"], "Wind south 15 knots."
                )

    def test_own_bulletin__wins_over_the_whole_lake_one(self) -> None:
        own = (
            "Forecast for Tonight and Saturday. - Eastern Lake Superior",
            "Wind north 25 knots.",
        )
        for entries in ((own, FORECAST, WAVES), (FORECAST, WAVES, own)):
            self.ingest(feed(*entries))

            western, eastern = self.daily_conditions()
            self.assertEqual(western["wind"]["from_direction"], "south")
            self.assertEqual(eastern["wind"]["from_direction"], "north")
            self.assertEqual(eastern["peak_wave_height_m"], 1.0)
