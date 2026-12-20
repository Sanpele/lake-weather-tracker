from django.test import SimpleTestCase

from weather_tracker.interpretation.bulletins import WindState
from weather_tracker.interpretation.steps import WindStep, peak_wind, read_wind_steps

REPORTED, LIGHT, VARIABLE = WindState.REPORTED, WindState.LIGHT, WindState.VARIABLE


class TestWindSteps(SimpleTestCase):
    def test_changes__each_become_a_step_with_its_time_phrase(self) -> None:
        steps = read_wind_steps(
            "Wind northeast 25 knots diminishing to northeast 15 early this\n"
            "evening and to northeast 10 near midnight. Wind backing to north 10 "
            "Monday morning then to northwest 10 near noon Monday. Wind increasing "
            "to south 15 Monday evening."
        )

        self.assertEqual(
            steps,
            (
                WindStep("", REPORTED, "northeast", 25),
                WindStep("early this evening", REPORTED, "northeast", 15),
                WindStep("near midnight", REPORTED, "northeast", 10),
                WindStep("Monday morning", REPORTED, "north", 10),
                WindStep("near noon Monday", REPORTED, "northwest", 10),
                WindStep("Monday evening", REPORTED, "south", 15),
            ),
        )

    def test_other_sentences__are_ignored(self) -> None:
        steps = read_wind_steps(
            "Wind south 20 knots. Scattered showers Saturday evening. "
            "Visibility 1 mile or less in snow."
        )

        self.assertEqual(steps, (WindStep("", REPORTED, "south", 20),))

    def test_light_and_variable__keep_their_state(self) -> None:
        steps = read_wind_steps(
            "Wind light becoming variable 10 knots this afternoon then "
            "increasing to west 15 to 20 near midnight."
        )

        self.assertEqual(
            steps,
            (
                WindStep("", LIGHT),
                WindStep("this afternoon", VARIABLE, None, 10),
                WindStep("near midnight", REPORTED, "west", 20),
            ),
        )

    def test_directions_ending_in_erly__are_read(self) -> None:
        steps = read_wind_steps(
            "Wind northwest 15 knots increasing to southwest 20 early this "
            "morning. Wind southwesterly 20 tonight and Sunday."
        )

        self.assertEqual(steps[-1], WindStep("tonight", REPORTED, "southwest", 20))

    def test_except_clause__is_an_exception_not_a_later_time(self) -> None:
        steps = read_wind_steps(
            "Wind west 20 knots diminishing to west 10 near midnight except "
            "north 15 near the east end."
        )

        self.assertEqual(
            steps[-1],
            WindStep("near the east end", REPORTED, "north", 15, exception=True),
        )
        self.assertFalse(steps[1].exception)

    def test_peak__is_the_strongest_step_including_exceptions(self) -> None:
        steps = read_wind_steps(
            "Wind west 10 knots increasing to west 15 this evening except "
            "northwest 25 near the west end."
        )

        self.assertEqual(peak_wind(steps).speed_knots, 25)

    def test_peak__is_the_earliest_on_a_tie(self) -> None:
        steps = read_wind_steps(
            "Wind south 15 knots increasing to south 25 this evening then "
            "veering to west 25 near midnight."
        )

        self.assertEqual(peak_wind(steps).when, "this evening")

    def test_peak__is_none_when_no_speed_is_stated(self) -> None:
        self.assertIsNone(peak_wind(read_wind_steps("Wind light.")))
        self.assertIsNone(peak_wind(read_wind_steps("")))
