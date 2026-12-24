from typing import Any

import requests
import structlog
import xmltodict
from rest_framework import status
from rest_framework.exceptions import APIException

from weather_tracker.feed.feeds import Feed

REQUEST_TIMEOUT_SECONDS = 20

logger = structlog.get_logger(__name__)


class ScraperError(APIException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "Scraper Error"
    default_code = "scraper_error"


def get_request(url: str) -> str or None:
    response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
    if response.status_code == 200:
        return response.text
    else:
        logger.error(
            "Request failed", status_code=response.status_code, body=response.text
        )
        return None


class GovWeatherRequest:
    def __init__(self, feed: Feed) -> None:
        self.feed = feed

    def get(self) -> dict[str, Any]:
        try:
            weather_xml = get_request(self.feed.url)
            weather_dict = xmltodict.parse(weather_xml)
            return weather_dict
        except Exception as e:
            logger.error("Could not fetch the feed", feed=self.feed.code, error=str(e))
            raise ScraperError() from e
