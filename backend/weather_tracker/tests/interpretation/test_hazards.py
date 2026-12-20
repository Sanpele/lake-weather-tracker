from django.test import SimpleTestCase

from weather_tracker.interpretation.hazards import HazardLine, read_hazards


class TestHazards(SimpleTestCase):
    def test_each_weather_sentence__is_a_line_with_its_kinds(self) -> None:
        lines = read_hazards(
            "Wind south 15 knots.  Scattered showers this evening with a risk "
            "of thunderstorms. Fog patches dissipating this\nmorning."
        )

        self.assertEqual(
            lines,
            (
                HazardLine(
                    "Scattered showers this evening with a risk of thunderstorms.",
                    ("showers", "thunderstorms"),
                ),
                HazardLine("Fog patches dissipating this morning.", ("fog",)),
            ),
        )

    def test_freezing_kinds__are_not_also_read_as_rain_or_drizzle(self) -> None:
        cases = [
            ("Risk of freezing spray overnight.", ("freezing_spray",)),
            ("Periods of freezing rain early this morning.", ("freezing_rain",)),
            ("Freezing drizzle this evening.", ("freezing_drizzle",)),
            ("Periods of rain changing to snow overnight.", ("rain", "snow")),
        ]
        for sentence, kinds in cases:
            with self.subTest(sentence=sentence):
                self.assertEqual(read_hazards(sentence)[0].kinds, kinds)

    def test_every_listed_kind__is_read(self) -> None:
        cases = [
            ("Scattered flurries.", "flurries"),
            ("Snow overnight.", "snow"),
            ("Periods of drizzle ending this morning.", "drizzle"),
            ("Smoke.", "smoke"),
            ("Risk of waterspouts this afternoon.", "waterspouts"),
        ]
        for sentence, kind in cases:
            with self.subTest(sentence=sentence):
                self.assertEqual(read_hazards(sentence)[0].kinds, (kind,))

    def test_wind_and_visibility_sentences__are_not_hazards(self) -> None:
        self.assertEqual(
            read_hazards("Wind light. Visibility 1 mile or less in snow."), ()
        )

    def test_unknown_sentence__is_left_out_and_logged(self) -> None:
        with self.assertLogs(
            "weather_tracker.interpretation.hazards", "WARNING"
        ) as logs:
            lines = read_hazards("Sea state confused. Fog patches.")

        self.assertEqual([line.kinds for line in lines], [("fog",)])
        self.assertIn("Sea state confused.", logs.output[0])
