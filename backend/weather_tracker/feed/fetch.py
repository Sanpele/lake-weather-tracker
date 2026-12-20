import logging
from typing import Any

import requests
import xmltodict
from rest_framework import status
from rest_framework.exceptions import APIException

REQUEST_TIMEOUT_SECONDS = 20

logger = logging.getLogger(__name__)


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
            f"Request failed with status code {response.status_code}, error message: {response.text}"
        )
        return None


class GovWeatherRequest:
    XML_URL = "https://weather.gc.ca/rss/marine/08500_e.xml"
    logger = logging.getLogger(__name__)

    def get(self) -> dict[str, Any]:
        try:
            weather_xml = get_request(self.XML_URL)
            weather_dict = xmltodict.parse(weather_xml)
            return weather_dict
        except Exception as e:
            self.logger.error(e)
            raise ScraperError() from e
