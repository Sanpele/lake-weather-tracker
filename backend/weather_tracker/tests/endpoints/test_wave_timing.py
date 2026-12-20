from weather_tracker.tests.endpoints.helpers import WeatherEndpointTestCase, feed

TITLE = "Waves for Today - Eastern Lake Superior"


class TestWaveTiming(WeatherEndpointTestCase):
    def eastern(self, text: str) -> dict:
        self.ingest(feed((TITLE, text)))
        _western, eastern = self.daily_conditions()
        return eastern

    def test_changing_waves__give_their_steps(self) -> None:
        eastern = self.eastern(
            "Waves 0.5 metres or less building to 1 this evening and to 1.5 late "
            "overnight."
        )

        self.assertEqual(
            eastern["wave_steps"],
            [
                {"when": "", "height_m": 0.5, "or_less": True},
                {"when": "this evening", "height_m": 1.0, "or_less": False},
                {"when": "late overnight", "height_m": 1.5, "or_less": False},
            ],
        )

    def test_exceptions__are_left_out_but_still_count_towards_the_peak(self) -> None:
        eastern = self.eastern(
            "Waves 1 to 1.5 metres except 2 over northern sections Wednesday afternoon."
        )

        self.assertEqual(
            eastern["wave_steps"], [{"when": "", "height_m": 1.5, "or_less": False}]
        )
        self.assertEqual(eastern["peak_wave_height_m"], 2.0)

    def test_no_wave_bulletin__has_no_steps(self) -> None:
        self.ingest(feed(("Forecast for Today - Eastern Lake Superior", "Wind light.")))

        _western, eastern = self.daily_conditions()

        self.assertEqual(eastern["wave_steps"], [])
