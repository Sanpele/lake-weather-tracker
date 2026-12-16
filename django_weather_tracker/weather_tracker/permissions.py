import hmac

import structlog
from django.conf import settings
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

logger = structlog.get_logger(__name__)


class HasScrapeToken(BasePermission):
    """Allows only the caller that knows SCRAPE_TOKEN. An unset token allows nobody."""

    message = "A valid scrape token is required"

    def has_permission(self, request: Request, view: APIView) -> bool:

        if not settings.SCRAPE_TOKEN:
            logger.error("SCRAPE_TOKEN is not set, so every scrape is rejected")
            return False

        sent = request.headers.get("Authorization", "")
        expected = f"Bearer {settings.SCRAPE_TOKEN}"
        return hmac.compare_digest(sent.encode(), expected.encode())
