from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import structlog
from django.db import DatabaseError
from django.utils import timezone
from django.utils.cache import patch_cache_control
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from weather_tracker.daily_conditions import (
    build_daily_conditions,
    build_past_conditions,
)
from weather_tracker.db_managers.weather_report_manager import WeatherReportManager
from weather_tracker.exceptions import ScraperError
from weather_tracker.parsers.marine_xml_api_parser import MarineXmlAPIParser
from weather_tracker.permissions import HasScrapeToken
from weather_tracker.scraping_logic.weather_web_scraper import GovWeatherRequest
from weather_tracker.serializers.weather_report_serializer import (
    WeatherReportSerializer,
)

logger = structlog.get_logger(__name__)

CALENDAR_TIME_ZONE = ZoneInfo("America/Winnipeg")
# The past doesn't change, but a deploy can change how we read its Bulletins
PAST_MAX_AGE_SECONDS = 24 * 60 * 60


class WeatherForecastView(APIView):
    authentication_classes = []  # the scrape token is the only way in
    permission_classes = [HasScrapeToken]
    http_method_names = ["get", "post"]

    def get(self, request: Request) -> Response:
        weather_dict = GovWeatherRequest().get()
        weather_report_list = MarineXmlAPIParser().parse(weather_dict)
        serializer = WeatherReportSerializer(weather_report_list, many=True)
        return Response(serializer.data)

    def post(self, request: Request) -> Response:
        try:
            weather_dict = GovWeatherRequest().get()
            weather_report_list = MarineXmlAPIParser().parse(weather_dict)
        except ScraperError:
            weather_report_list = []
        if not weather_report_list:
            logger.error("Could not read the marine feed")
            return Response(
                {"success": False, "info": "Could not read the marine feed"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        try:
            manager = WeatherReportManager()
            saved, already_saved = manager.save_list(weather_report_list)
            manager.record_feed_check(weather_report_list[0].updated_time)
        except DatabaseError:
            logger.exception("Could not save the marine feed")
            return Response(
                {"success": False, "info": "Could not save the feed"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(
            {
                "success": True,
                "info": "Feed saved",
                "saved": saved,
                "already_saved": already_saved,
            }
        )


class DailyWeatherReportView(APIView):
    """The current Daily conditions, or with ?at=<ISO datetime>, Past conditions."""

    http_method_names = ["get"]

    def get(self, request: Request) -> Response:
        now = timezone.now()
        at = None
        if "at" in request.query_params:
            at = _parse_moment(request.query_params["at"])
            if at is None or at > now:
                return Response(
                    {
                        "success": False,
                        "info": "at must be a past ISO datetime with a UTC offset",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        logger.info("Daily Weather Report", at=at and at.isoformat())

        try:
            manager = WeatherReportManager()
            conditions = self._past(manager, at) if at else self._current(manager, now)
            first_feed = manager.first_feed()
        except DatabaseError:
            logger.exception("Could not read daily weather reports")
            return Response(
                {"success": False, "info": "Weather data is unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        response = Response(
            {
                "success": True,
                "earliest_date": first_feed
                and first_feed.astimezone(CALENDAR_TIME_ZONE).date(),
                **conditions,
            }
        )
        if at:
            patch_cache_control(response, public=True, max_age=PAST_MAX_AGE_SECONDS)
        return response

    def _current(self, manager: WeatherReportManager, now: datetime) -> dict:
        return build_daily_conditions(
            manager.get_latest_weather_reports(), manager.last_feed_check(), now
        )

    def _past(self, manager: WeatherReportManager, at: datetime) -> dict:
        feed_updated_at, checked_at = manager.feed_read_by(at)
        reports = (
            manager.get_reports_in_feed(feed_updated_at) if feed_updated_at else []
        )
        return build_past_conditions(reports, feed_updated_at, checked_at, at)


def _parse_moment(text: str) -> datetime | None:
    try:
        moment = datetime.fromisoformat(text)
        return moment.astimezone(UTC) if moment.tzinfo else None
    except (ValueError, OverflowError):
        return None
