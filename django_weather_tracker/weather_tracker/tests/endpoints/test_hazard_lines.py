from weather_tracker.tests.endpoints.helpers import WeatherEndpointTestCase, feed


class TestHazardLines(WeatherEndpointTestCase):
    def test_forecast_hazards__are_on_the_regions_conditions(self) -> None:
        self.ingest(
            feed(
                (
                    "Forecast for Today - Eastern Lake Superior",
                    "Wind south 15 knots.  Risk of freezing spray overnight.",
                )
            )
        )

        western, eastern = self.daily_conditions()

        self.assertEqual(
            eastern["hazards"],
            [
                {
                    "text": "Risk of freezing spray overnight.",
                    "kinds": ["freezing_spray"],
                }
            ],
        )
        self.assertEqual(western["hazards"], [])
