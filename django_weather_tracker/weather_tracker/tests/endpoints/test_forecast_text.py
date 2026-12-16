from weather_tracker.tests.endpoints.helpers import WeatherEndpointTestCase, feed

FORECAST = (
    "Forecast for Today - Eastern Lake Superior",
    "Wind southwest 15 knots increasing\nto 25 near noon.  Fog patches.",
)
WAVES = (
    "Waves for Today - Eastern Lake Superior",
    "Waves 1 metre building to 1.5\nthis evening.",
)
# ISSUE_LINE in helpers: 10:30 AM EDT 16 June 2026
ISSUED_AT = "2026-06-16T10:30:00-04:00"


class TestForecastText(WeatherEndpointTestCase):
    def conditions(self, *entries: tuple[str, ...]) -> dict[str, dict]:
        self.ingest(feed(*entries))
        return {c["region"]["id"]: c for c in self.daily_conditions()}

    def test_forecast_and_wave_text__come_with_their_issue_time(self) -> None:
        eastern = self.conditions(FORECAST, WAVES)["eastern_lake_superior"]

        self.assertEqual(
            eastern["forecast_text"],
            {
                "text": "Wind southwest 15 knots increasing to 25 near noon. "
                "Fog patches.",
                "issued_at": ISSUED_AT,
            },
        )
        self.assertEqual(
            eastern["wave_text"],
            {
                "text": "Waves 1 metre building to 1.5 this evening.",
                "issued_at": ISSUED_AT,
            },
        )

    def test_region_without_bulletins__has_no_text(self) -> None:
        western = self.conditions(FORECAST, WAVES)["western_lake_superior"]

        self.assertIsNone(western["forecast_text"])
        self.assertIsNone(western["wave_text"])
