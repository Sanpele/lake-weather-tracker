from weather_tracker.tests.endpoints.helpers import (
    EASTERN_FORECAST,
    FEED_UPDATED,
    LATER_FEED_UPDATED,
    WeatherEndpointTestCase,
    feed,
)

LINK = "https://www.weather.gc.ca/marine"


def warning(title: str) -> tuple[str, str]:
    # Warning Bulletins carry only an issue line, which feed() adds
    return (title, "")


class TestActiveWarnings(WeatherEndpointTestCase):
    def warnings_by_region(
        self, *entries: tuple[str, ...], updated: str = FEED_UPDATED
    ) -> dict[str, list]:
        self.ingest(feed(EASTERN_FORECAST, *entries, updated=updated))

        return {c["region"]["id"]: c["warnings"] for c in self.daily_conditions()}

    def test_warning_in_effect__is_on_its_regions_card_only(self) -> None:
        warnings = self.warnings_by_region(
            warning("GALE WARNING IN EFFECT, Eastern Lake Superior")
        )

        self.assertEqual(
            warnings["eastern_lake_superior"],
            [
                {
                    "kind": "GALE_WARNING",
                    "name": "Gale warning",
                    "status": "in_effect",
                    "whole_lake": False,
                    "link": LINK,
                }
            ],
        )
        self.assertEqual(warnings["western_lake_superior"], [])

    def test_watch__is_named_as_a_watch(self) -> None:
        warnings = self.warnings_by_region(
            warning("STRONG WIND WATCH IN EFFECT, Western Lake Superior")
        )

        [watch] = warnings["western_lake_superior"]
        self.assertEqual(watch["name"], "Strong wind watch")
        self.assertEqual(watch["status"], "watch")

    def test_ended_warning__is_not_shown(self) -> None:
        warnings = self.warnings_by_region(
            warning("GALE WARNING ENDED, Eastern Lake Superior")
        )

        self.assertEqual(warnings["eastern_lake_superior"], [])

    def test_whole_lake_warning__is_on_both_cards(self) -> None:
        warnings = self.warnings_by_region(
            warning("STORM WARNING IN EFFECT, Lake Superior")
        )

        for region in ("eastern_lake_superior", "western_lake_superior"):
            with self.subTest(region=region):
                [storm] = warnings[region]
                self.assertEqual(storm["kind"], "STORM_WARNING")
                self.assertTrue(storm["whole_lake"])

    def test_several_warnings__most_urgent_first(self) -> None:
        warnings = self.warnings_by_region(
            warning("FREEZING SPRAY WARNING IN EFFECT, Eastern Lake Superior"),
            warning("GALE WATCH IN EFFECT, Eastern Lake Superior"),
            warning("STRONG WIND WARNING IN EFFECT, Lake Superior"),
            warning("GALE WARNING IN EFFECT, Eastern Lake Superior"),
        )

        self.assertEqual(
            [w["name"] for w in warnings["eastern_lake_superior"]],
            [
                "Gale warning",
                "Strong wind warning",
                "Freezing spray warning",
                "Gale watch",
            ],
        )

    def test_warning_dropped_from_the_feed__is_no_longer_shown(self) -> None:
        self.warnings_by_region(
            warning("GALE WARNING IN EFFECT, Eastern Lake Superior")
        )

        warnings = self.warnings_by_region(updated=LATER_FEED_UPDATED)

        self.assertEqual(warnings["eastern_lake_superior"], [])
