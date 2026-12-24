from datetime import datetime
from typing import Any
from unittest.mock import patch

from django.http import HttpResponse
from django.test import TestCase, override_settings

from weather_tracker.feed.feeds import LAKE_SUPERIOR

SCRAPE_TOKEN = "test-scrape-token"
GET_REQUEST = "weather_tracker.feed.fetch.get_request"
ISSUE_LINE = "&#60;br/>Issued 10:30  AM EDT 16 June 2026"
FEED_UPDATED = "2026-06-16T14:26:57Z"
LATER_FEED_UPDATED = "2026-06-16T20:26:57Z"
PUBLISHED = "2026-06-16T14:30:00Z"
LATER_PUBLISHED = "2026-06-16T20:30:00Z"

EASTERN_FORECAST = (
    "Forecast for Today - Eastern Lake Superior",
    "Wind south 15 knots.",
)

EASTERN_EXTENDED = (
    "Extended Forecast - Eastern Lake Superior",
    "Friday: Wind light.",
    "2026-06-16T12:00:00Z",
)


def entry(index: int, title: str, text: str, published: str = PUBLISHED) -> str:
    return f"""<entry>
        <title>{title}</title>
        <link type="text/html" href="https://www.weather.gc.ca/marine"/>
        <published>{published}</published>
        <summary type="html">{text}{ISSUE_LINE}</summary>
        <id>tag:weather.gc.ca,2013-04-16:{index}</id>
        </entry>"""


def feed(*entries: tuple[str, ...], updated: str = FEED_UPDATED) -> str:
    body = "".join(entry(index, *e) for index, e in enumerate(entries))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
    <updated>{updated}</updated>{body}</feed>"""


@override_settings(SCRAPE_TOKEN=SCRAPE_TOKEN)
class WeatherEndpointTestCase(TestCase):
    """Scrapes only Lake Superior's Feed, unless a test lists other Feeds."""

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        only_superior = patch("weather_tracker.api.views.FEEDS", (LAKE_SUPERIOR,))
        only_superior.start()
        cls.addClassCleanup(only_superior.stop)

    def scrape(self) -> HttpResponse:
        return self.client.post("/scrape/", HTTP_AUTHORIZATION=f"Bearer {SCRAPE_TOKEN}")

    def scrape_at(self, moment: datetime, xml: str) -> HttpResponse:
        with (
            patch("django.utils.timezone.now", return_value=moment),
            patch(GET_REQUEST, return_value=xml),
        ):
            return self.scrape()

    def ingest(self, xml: str) -> dict[str, Any]:
        with patch(GET_REQUEST, return_value=xml):
            return self.scrape().json()

    def daily_conditions(self) -> dict[str, Any]:

        response = self.client.get("/daily-conditions/")
        self.assertEqual(response.status_code, 200)
        return response.json()["daily_conditions"]
