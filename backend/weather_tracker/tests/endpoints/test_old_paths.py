from unittest.mock import patch

from weather_tracker.models import Bulletin
from weather_tracker.tests.endpoints.helpers import (
    EASTERN_FORECAST,
    GET_REQUEST,
    SCRAPE_TOKEN,
    WeatherEndpointTestCase,
    feed,
)


class TestOldPaths(WeatherEndpointTestCase):
    """The paths from before #99 keep working until #102, while callers move over."""

    def test_weather_report__serves_daily_conditions(self) -> None:
        response = self.client.get("/weather-report/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), self.client.get("/daily-conditions/").json())

    def test_post_weather__scrapes(self) -> None:
        with patch(GET_REQUEST, return_value=feed(EASTERN_FORECAST)):
            response = self.client.post(
                "/weather/", HTTP_AUTHORIZATION=f"Bearer {SCRAPE_TOKEN}"
            )

        self.assertEqual(response.json()["saved"], 1)
        self.assertEqual(Bulletin.objects.count(), 1)

    def test_get_weather__is_gone(self) -> None:
        with patch(GET_REQUEST, return_value=feed(EASTERN_FORECAST)) as fetch:
            response = self.client.get(
                "/weather/", HTTP_AUTHORIZATION=f"Bearer {SCRAPE_TOKEN}"
            )

        self.assertEqual(response.status_code, 405)
        fetch.assert_not_called()
