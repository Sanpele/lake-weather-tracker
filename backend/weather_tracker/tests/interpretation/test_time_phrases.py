from datetime import datetime, timedelta, timezone

from django.test import SimpleTestCase

from weather_tracker.interpretation.time_phrases import approximate_time

EDT = timezone(timedelta(hours=-4))
# A Saturday evening issue, as Environment Canada's 6:30 PM forecast
ISSUED = datetime(2026, 6, 13, 18, 30, tzinfo=EDT)


def at(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 6, day, hour, minute, tzinfo=EDT)


class TestTimePhrases(SimpleTestCase):
    def test_phrases__are_placed_from_the_issue_day(self) -> None:
        cases = [
            ("this evening", at(13, 20)),
            ("early this evening", at(13, 18)),
            ("late this evening", at(13, 22)),
            ("near midnight", at(14, 0)),
            ("overnight", at(14, 2)),
            ("late overnight", at(14, 4)),
            ("tonight", at(13, 22)),
            ("Sunday morning", at(14, 9)),
            ("early Sunday afternoon", at(14, 13)),
            ("near noon Monday", at(15, 12)),
            ("Saturday evening", at(13, 20)),
            ("Tuesday", at(16, 12)),
        ]
        for phrase, expected in cases:
            with self.subTest(phrase=phrase):
                self.assertEqual(approximate_time(phrase, ISSUED), expected)

    def test_phrases__keep_their_order_through_a_forecast(self) -> None:
        phrases = [
            "early this evening",
            "this evening",
            "near midnight",
            "late overnight",
            "Sunday morning",
            "near noon Sunday",
            "Sunday evening",
            "Monday morning",
        ]
        times = [approximate_time(p, ISSUED) for p in phrases]

        self.assertEqual(times, sorted(times))

    def test_unknown_phrase__is_not_placed(self) -> None:
        for phrase in ("over southern sections Wednesday afternoon", "", "soon"):
            with self.subTest(phrase=phrase):
                self.assertIsNone(approximate_time(phrase, ISSUED))
