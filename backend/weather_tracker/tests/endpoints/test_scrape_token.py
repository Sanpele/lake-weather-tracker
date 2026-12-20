from unittest.mock import patch

from django.test import override_settings

from weather_tracker.models import Bulletin
from weather_tracker.tests.endpoints.helpers import (
    EASTERN_FORECAST,
    GET_REQUEST,
    SCRAPE_TOKEN,
    WeatherEndpointTestCase,
    feed,
)


class TestScrapeToken(WeatherEndpointTestCase):
    def assert_rejected_without_fetching(self, **headers: str) -> None:

        for method in (self.client.get, self.client.post):
            with self.subTest(method=method.__name__):
                with patch(GET_REQUEST, return_value=feed(EASTERN_FORECAST)) as fetch:
                    response = method("/scrape/", **headers)

                self.assertEqual(response.status_code, 403)
                fetch.assert_not_called()
                self.assertEqual(Bulletin.objects.count(), 0)

    def test_no_token__is_rejected(self) -> None:
        self.assert_rejected_without_fetching()

    def test_wrong_token__is_rejected(self) -> None:
        for sent in (
            "Bearer wrong",
            "Bearer ",
            f"Basic {SCRAPE_TOKEN}",
            SCRAPE_TOKEN,
            "Bearer caf\u00e9",
        ):
            with self.subTest(sent=sent):
                self.assert_rejected_without_fetching(HTTP_AUTHORIZATION=sent)

    def test_unset_token__rejects_everything_and_logs_an_error(self) -> None:
        with override_settings(SCRAPE_TOKEN=""):
            for sent in ("", "Bearer ", f"Bearer {SCRAPE_TOKEN}"):
                with self.subTest(sent=sent):
                    with patch("weather_tracker.permissions.logger") as logger:
                        self.assert_rejected_without_fetching(HTTP_AUTHORIZATION=sent)

                    logger.error.assert_called()

    def test_right_token__can_scrape(self) -> None:
        self.assertEqual(self.ingest(feed(EASTERN_FORECAST))["saved"], 1)

    def test_get__is_not_allowed_even_with_the_right_token(self) -> None:
        with patch(GET_REQUEST, return_value=feed(EASTERN_FORECAST)) as fetch:
            response = self.client.get(
                "/scrape/", HTTP_AUTHORIZATION=f"Bearer {SCRAPE_TOKEN}"
            )

        self.assertEqual(response.status_code, 405)
        fetch.assert_not_called()

    def test_daily_conditions__stay_public(self) -> None:
        self.assertEqual(self.client.get("/daily-conditions/").status_code, 200)
