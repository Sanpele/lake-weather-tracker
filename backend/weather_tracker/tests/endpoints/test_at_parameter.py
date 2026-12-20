from datetime import UTC, datetime, timedelta

from django.utils import timezone

from weather_tracker.tests.endpoints.helpers import (
    EASTERN_FORECAST,
    WeatherEndpointTestCase,
    feed,
)


class TestAtParameter(WeatherEndpointTestCase):
    def test_offset__is_honoured_and_the_moment_is_returned(self) -> None:
        response = self.client.get(
            "/daily-conditions/", {"at": "2026-06-16T15:00:00-05:00"}
        )

        self.assertEqual(response.json()["at"], "2026-06-16T20:00:00Z")

    def test_unusable_moments__are_refused(self) -> None:
        tomorrow = (timezone.now() + timedelta(days=1)).isoformat()
        for at in (
            "",
            "yesterday",
            "2026-06-31T15:00:00Z",
            "2026-06-16T15:00:00",
            "0001-01-01T00:00:00+14:00",
            tomorrow,
        ):
            with self.subTest(at=at):
                response = self.client.get("/daily-conditions/", {"at": at})

                self.assertEqual(response.status_code, 400)
                self.assertNotIn("Cache-Control", response.headers)

    def test_only_past_conditions__can_be_cached(self) -> None:
        past = self.client.get("/daily-conditions/", {"at": "2026-06-16T15:00:00Z"})
        current = self.client.get("/daily-conditions/")

        self.assertEqual(past.headers["Cache-Control"], "public, max-age=86400")
        self.assertNotIn("Cache-Control", current.headers)
        self.assertIsNone(current.json()["at"])

    def test_earliest_date__is_the_first_feeds_day_in_winnipeg(self) -> None:
        self.assertIsNone(self.client.get("/daily-conditions/").json()["earliest_date"])

        # 10:30 PM on June 15 in Winnipeg
        self.scrape_at(
            datetime(2026, 6, 16, 3, 30, tzinfo=UTC),
            feed(EASTERN_FORECAST, updated="2026-06-16T03:30:00Z"),
        )

        report = self.client.get("/daily-conditions/").json()
        self.assertEqual(report["earliest_date"], "2026-06-15")
