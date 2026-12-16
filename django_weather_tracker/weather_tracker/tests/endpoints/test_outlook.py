from weather_tracker.tests.endpoints.helpers import WeatherEndpointTestCase, feed

# The feed escapes line breaks in Bulletin text, as the real feed does
EXTENDED = (
    "Extended Forecast - Eastern Lake Superior",
    (
        "Sunday: Wind northwest 20 knots.&#60;br/>Monday: Wind light increasing to "
        "southeast 25 knots\n late in the day.&#60;br/>Tuesday: Wind light becoming "
        "east 15 knots."
    ),
)


class TestOutlook(WeatherEndpointTestCase):
    def outlooks(self, *entries: tuple[str, ...]) -> dict[str, list]:
        self.ingest(feed(*entries))
        return {c["region"]["id"]: c["outlook"] for c in self.daily_conditions()}

    def test_extended_forecast__gives_three_days_of_wind_steps(self) -> None:
        outlook = self.outlooks(EXTENDED)["eastern_lake_superior"]

        self.assertEqual(
            outlook,
            [
                {
                    "day": "Sunday",
                    "text": "Wind northwest 20 knots.",
                    "steps": [
                        {
                            "when": "",
                            "state": "reported",
                            "from_direction": "northwest",
                            "speed_knots": 20.0,
                        }
                    ],
                },
                {
                    "day": "Monday",
                    "text": "Wind light increasing to southeast 25 knots late in "
                    "the day.",
                    "steps": [
                        {
                            "when": "",
                            "state": "light",
                            "from_direction": None,
                            "speed_knots": None,
                        },
                        {
                            "when": "late in the day",
                            "state": "reported",
                            "from_direction": "southeast",
                            "speed_knots": 25.0,
                        },
                    ],
                },
                {
                    "day": "Tuesday",
                    "text": "Wind light becoming east 15 knots.",
                    "steps": [
                        {
                            "when": "",
                            "state": "light",
                            "from_direction": None,
                            "speed_knots": None,
                        },
                        {
                            "when": "",
                            "state": "reported",
                            "from_direction": "east",
                            "speed_knots": 15.0,
                        },
                    ],
                },
            ],
        )

    def test_unreadable_day__keeps_its_text_with_no_steps(self) -> None:
        outlook = self.outlooks(
            (
                "Extended Forecast - Eastern Lake Superior",
                "Sunday: Winds unsettled.",
            )
        )["eastern_lake_superior"]

        self.assertEqual(
            outlook, [{"day": "Sunday", "text": "Winds unsettled.", "steps": []}]
        )

    def test_region_without_an_extended_forecast__has_an_empty_outlook(self) -> None:
        self.assertEqual(self.outlooks(EXTENDED)["western_lake_superior"], [])
