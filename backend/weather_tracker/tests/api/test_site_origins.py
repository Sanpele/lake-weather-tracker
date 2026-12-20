from django.test import SimpleTestCase

ALLOW_ORIGIN = "access-control-allow-origin"


class TestSiteOrigins(SimpleTestCase):
    """Which sites' pages may call the API from the browser."""

    def preflight(self, origin: str) -> str | None:
        response = self.client.options(
            "/daily-conditions/",
            HTTP_ORIGIN=origin,
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET",
        )
        return response.headers.get(ALLOW_ORIGIN)

    def test_site_addresses__are_allowed(self) -> None:
        for origin in (
            "https://lake-weather-tracker.vercel.app",
            "https://lake-superior-weather-tracker.vercel.app",
        ):
            with self.subTest(origin=origin):
                self.assertEqual(self.preflight(origin), origin)

    def test_other_site__is_not_allowed(self) -> None:
        self.assertIsNone(self.preflight("https://example.com"))
