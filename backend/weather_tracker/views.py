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
from weather_tracker.db_managers.weather_report_manager import BulletinManager
from weather_tracker.exceptions import ScraperError
from weather_tracker.parsers.marine_xml_api_parser import MarineXmlAPIParser
from weather_tracker.permissions import HasScrapeToken
from weather_tracker.scraping_logic.weather_web_scraper import GovWeatherRequest
from weather_tracker.serializers.weather_report_serializer import (
    BulletinSerializer,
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
        bulletins = MarineXmlAPIParser().parse(weather_dict)
        serializer = BulletinSerializer(bulletins, many=True)
        return Response(serializer.data)

    def post(self, request: Request) -> Response:
        try:
            weather_dict = GovWeatherRequest().get()
            bulletins = MarineXmlAPIParser().parse(weather_dict)
        except ScraperError:
            bulletins = []
        if not bulletins:
            logger.error("Could not read the marine feed")
            return Response(
                {"success": False, "info": "Could not read the marine feed"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        try:
            manager = BulletinManager()
            saved, already_saved = manager.save_list(bulletins)
            manager.record_feed_check(bulletins[0].first_seen_at)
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


class DailyConditionsView(APIView):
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
        logger.info("Daily conditions", at=at and at.isoformat())

        try:
            manager = BulletinManager()
            conditions = self._past(manager, at) if at else self._current(manager, now)
            first_feed = manager.first_feed()
        except DatabaseError:
            logger.exception("Could not read Daily conditions")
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

    def _current(self, manager: BulletinManager, now: datetime) -> dict:
        return build_daily_conditions(
            manager.current_bulletins(), manager.last_feed_check(), now
        )

    def _past(self, manager: BulletinManager, at: datetime) -> dict:
        feed_updated_at, checked_at = manager.feed_read_by(at)
        bulletins = (
            manager.bulletins_in_feed(feed_updated_at) if feed_updated_at else []
        )
        return build_past_conditions(bulletins, feed_updated_at, checked_at, at)


def _parse_moment(text: str) -> datetime | None:
    try:
        moment = datetime.fromisoformat(text)
        return moment.astimezone(UTC) if moment.tzinfo else None
    except (ValueError, OverflowError):
        return None
