from datetime import datetime, timedelta, timezone

from django.test import SimpleTestCase

from weather_tracker.api.timeline import TimelineEntry, build_timeline
from weather_tracker.interpretation.steps import read_wave_steps, read_wind_steps

ISSUED = datetime(2026, 6, 13, 18, 30, tzinfo=timezone(timedelta(hours=-4)))


class TestTimeline(SimpleTestCase):
    def test_wind_and_waves__merge_in_time_order(self) -> None:
        wind = read_wind_steps(
            "Wind southwest 15 knots increasing to southwest 25 near midnight "
            "then veering to west 15 Sunday morning."
        )
        waves = read_wave_steps("Waves 1 metre building to 1.5 this evening.")

        entries = build_timeline(wind, ISSUED, waves, ISSUED)

        self.assertEqual(
            entries,
            [
                TimelineEntry("", wind=wind[0], waves=waves[0]),
                TimelineEntry("this evening", waves=waves[1]),
                TimelineEntry("near midnight", wind=wind[1]),
                TimelineEntry("Sunday morning", wind=wind[2]),
            ],
        )

    def test_same_phrase__shares_an_entry(self) -> None:
        wind = read_wind_steps("Wind west 10 knots increasing to west 20 this evening.")
        waves = read_wave_steps("Waves 0.5 metres building to 1 this evening.")

        entries = build_timeline(wind, ISSUED, waves, ISSUED)

        self.assertEqual(entries[1], TimelineEntry("this evening", wind[1], waves[1]))

    def test_exceptions_and_unplaceable_steps__are_left_out(self) -> None:
        wind = read_wind_steps(
            "Wind north 20 knots diminishing to north 10 over southern sections "
            "Wednesday afternoon except northwest 15 near the east end."
        )

        with self.assertLogs("weather_tracker.api.timeline", "WARNING") as logs:
            entries = build_timeline(wind, ISSUED, (), None)

        self.assertEqual(entries, [TimelineEntry("", wind=wind[0])])
        self.assertIn("over southern sections Wednesday afternoon", logs.output[0])

    def test_no_bulletins__give_an_empty_timeline(self) -> None:
        self.assertEqual(build_timeline((), None, (), None), [])
