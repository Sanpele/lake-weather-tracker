from weather_tracker.tests.endpoints.helpers import WeatherEndpointTestCase, feed


class TestTimelineEntries(WeatherEndpointTestCase):
    def test_timeline__lists_wind_and_wave_steps_in_order(self) -> None:
        self.ingest(
            feed(
                (
                    "Forecast for Today - Eastern Lake Superior",
                    "Wind south 15 knots increasing to south 25 near midnight.",
                ),
                (
                    "Waves for Today - Eastern Lake Superior",
                    "Waves 1 metre building to 2 this evening.",
                ),
            )
        )

        western, eastern = self.daily_conditions()

        self.assertEqual(
            [
                (
                    e["when"],
                    e["wind"] and e["wind"]["speed_knots"],
                    e["waves"] and e["waves"]["height_m"],
                )
                for e in eastern["timeline"]
            ],
            [
                ("", 15.0, 1.0),
                ("this evening", None, 2.0),
                ("near midnight", 25.0, None),
            ],
        )
        self.assertEqual(western["timeline"], [])
