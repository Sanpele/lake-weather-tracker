from django.test import SimpleTestCase

from weather_tracker.interpretation.bulletins import interpret_bulletin


class TestAreas(SimpleTestCase):
    def test_titles__give_the_area_as_environment_canada_names_it(self) -> None:
        cases = [
            ("Forecast for Today Tonight and Monday. - Eastern Lake Ontario", "Eastern Lake Ontario"),
            ("Waves for Today Tonight and Monday. - Southern Georgian Bay", "Southern Georgian Bay"),
            ("Extended Forecast - Lake Winnipeg - south basin", "Lake Winnipeg - south basin"),
            ("Forecast for Tonight and Friday. - Great Slave Lake - east arm", "Great Slave Lake - east arm"),
            ("GALE WARNING IN EFFECT, Northern Lake Huron", "Northern Lake Huron"),
            ("FREEZING SPRAY WARNING ENDED , Western Lake Superior", "Western Lake Superior"),
            ("STRONG WIND WARNING IN EFFECT, Lake Superior", "Lake Superior"),
        ]  # fmt: skip
        for title, area in cases:
            with self.subTest(title=title):
                self.assertEqual(interpret_bulletin(title, "").area, area)

    def test_title_naming_no_area__gives_a_blank_area(self) -> None:
        for title in ("Forecasts have ended for the season", "", "GALE WARNING"):
            with self.subTest(title=title):
                self.assertEqual(interpret_bulletin(title, "").area, "")
