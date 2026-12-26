from datetime import UTC, datetime

import structlog
from django.db import DatabaseError
from django.utils import timezone
from django.utils.cache import patch_cache_control
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from weather_tracker.api.daily_conditions import (
    CALENDAR_TIME_ZONE,
    SHOWN_FEED,
    read_current_conditions,
    read_past_conditions,
)
from weather_tracker.api.interesting_weather import find_interesting_weather
from weather_tracker.api.permissions import HasScrapeToken
from weather_tracker.feed.feeds import FEEDS, Feed
from weather_tracker.feed.fetch import GovWeatherRequest, ScraperError
from weather_tracker.feed.parse import MarineXmlAPIParser
from weather_tracker.feed.store import BulletinManager

logger = structlog.get_logger(__name__)

# The past doesn't change, but a deploy can change how we read its Bulletins
PAST_MAX_AGE_SECONDS = 24 * 60 * 60


class ScrapeView(APIView):
    """Read each Feed and save its new Bulletins.

    A Feed that fails doesn't stop the others being saved, but the scrape still
    fails so the missed-scrape alert fires. Its status is the first failure's.
    """

    authentication_classes = []  # the scrape token is the only way in
    permission_classes = [HasScrapeToken]
    http_method_names = ["post"]

    def post(self, request: Request) -> Response:
        results = [_scrape_feed(feed) for feed in FEEDS]
        feeds = [body for _, body in results]
        failures = [(code, body) for code, body in results if not body["success"]]
        if failures:
            code, first = failures[0]
            return Response(
                {"success": False, "info": first["info"], "feeds": feeds},
                status=code,
            )
        return Response(
            {
                "success": True,
                "info": "Feeds saved",
                "saved": sum(body["saved"] for body in feeds),
                "already_saved": sum(body["already_saved"] for body in feeds),
                "feeds": feeds,
            }
        )


def _scrape_feed(feed: Feed) -> tuple[int, dict]:
    """Read and save one Feed, as (HTTP status, outcome)."""
    try:
        weather_dict = GovWeatherRequest(feed).get()
    except ScraperError:
        weather_dict = None
    try:
        bulletins = MarineXmlAPIParser(feed).parse(weather_dict) if weather_dict else []
    except Exception:
        # Any surprise in one Feed's shape must not stop the Feeds after it
        logger.exception("Could not parse the feed", feed=feed.code)
        bulletins = []
    if not bulletins:
        logger.error("Could not read the feed", feed=feed.code)
        return status.HTTP_502_BAD_GATEWAY, {
            "feed": feed.code,
            "success": False,
            "info": f"Could not read the {feed.name} feed",
        }

    try:
        saved, already_saved = BulletinManager(feed.code).save_feed(
            bulletins, bulletins[0].first_seen_at
        )
    except DatabaseError:
        logger.exception("Could not save the feed", feed=feed.code)
        return status.HTTP_503_SERVICE_UNAVAILABLE, {
            "feed": feed.code,
            "success": False,
            "info": f"Could not save the {feed.name} feed",
        }
    return status.HTTP_200_OK, {
        "feed": feed.code,
        "success": True,
        "saved": saved,
        "already_saved": already_saved,
    }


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
            manager = BulletinManager(SHOWN_FEED.code)
            conditions = (
                read_past_conditions(manager, at)
                if at
                else read_current_conditions(manager, now)
            )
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


class InterestingWeatherView(APIView):
    """The saved forecasts with the strongest wind and the highest waves."""

    http_method_names = ["get"]

    def get(self, request: Request) -> Response:
        try:
            weather = find_interesting_weather(
                BulletinManager(SHOWN_FEED.code), timezone.now()
            )
        except DatabaseError:
            logger.exception("Could not read Interesting weather")
            return Response(
                {"success": False, "info": "Weather data is unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({"success": True, **weather})


def _parse_moment(text: str) -> datetime | None:
    try:
        moment = datetime.fromisoformat(text)
        return moment.astimezone(UTC) if moment.tzinfo else None
    except (ValueError, OverflowError):
        return None
