from django.test import SimpleTestCase

from weather_tracker.interpretation.steps import WaveStep, read_wave_steps


class TestWaveSteps(SimpleTestCase):
    def test_changes__each_become_a_step_with_its_time_phrase(self) -> None:
        steps = read_wave_steps(
            "Waves 2 to 3 metres subsiding to 1 to 1.5 early this morning and\n"
            "to 0.5 to 1 early this evening. Waves building to 1 to 1.5 Monday\n"
            "morning."
        )

        self.assertEqual(
            steps,
            (
                WaveStep("", 3),
                WaveStep("early this morning", 1.5),
                WaveStep("early this evening", 1),
                WaveStep("Monday morning", 1.5),
            ),
        )

    def test_or_less_and_over_open_water__are_read(self) -> None:
        steps = read_wave_steps(
            "Over open water waves 0.5 metres or less building to 1 Saturday evening."
        )

        self.assertEqual(
            steps, (WaveStep("", 0.5, or_less=True), WaveStep("Saturday evening", 1))
        )

    def test_except_clause__is_an_exception_not_a_later_time(self) -> None:
        steps = read_wave_steps(
            "Waves 0.5 metres or less building to 1 this evening. Waves becoming 1 "
            "near noon Wednesday except 2 over northern sections."
        )

        self.assertEqual(steps[2], WaveStep("near noon Wednesday", 1))
        self.assertEqual(
            steps[3], WaveStep("over northern sections", 2, exception=True)
        )

    def test_steady_waves__are_one_step(self) -> None:
        self.assertEqual(read_wave_steps("Waves 1 metre."), (WaveStep("", 1),))
