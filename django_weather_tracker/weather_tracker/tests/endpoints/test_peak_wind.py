from weather_tracker.tests.endpoints.helpers import WeatherEndpointTestCase, feed

TITLE = "Forecast for Today - Eastern Lake Superior"


class TestPeakWind(WeatherEndpointTestCase):
    def eastern_wind(self, text: str) -> dict:
        self.ingest(feed((TITLE, text)))
        _western, eastern = self.daily_conditions()
        return eastern["wind"]

    def test_rising_wind__gives_its_peak(self) -> None:
        wind = self.eastern_wind(
            "Wind southwest 15 knots increasing to southwest 25 near noon "
            "then diminishing to west 15 this evening."
        )

        self.assertEqual(
            wind["peak"],
            {"from_direction": "southwest", "speed_knots": 25.0, "when": "near noon"},
        )

    def test_steady_or_falling_wind__has_no_peak(self) -> None:
        for text in (
            "Wind north 20 knots.",
            "Wind north 20 knots diminishing to north 10 this evening.",
            "Wind north 20 knots backing to northwest 20 this evening.",
        ):
            with self.subTest(text=text):
                self.assertIsNone(self.eastern_wind(text)["peak"])

    def test_light_opening_wind__gives_any_stated_speed_as_its_peak(self) -> None:
        wind = self.eastern_wind(
            "Wind light becoming northeast 15 knots late overnight."
        )

        self.assertEqual(wind["peak"]["speed_knots"], 15.0)
        self.assertEqual(wind["peak"]["when"], "late overnight")

    def test_no_forecast__has_no_peak(self) -> None:
        self.ingest(feed(("Waves for Today - Eastern Lake Superior", "Waves 1 metre.")))

        _western, eastern = self.daily_conditions()

        self.assertIsNone(eastern["wind"]["peak"])
