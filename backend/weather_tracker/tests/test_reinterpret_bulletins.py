from datetime import UTC, datetime
from io import StringIO
from typing import Any

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from weather_tracker.models import Bulletin

PUBLISHED = datetime(2026, 6, 16, 14, 30, tzinfo=UTC)
ISSUE_LINE = "<br/>Issued 10:30  AM EDT 16 June 2026"


def stored_bulletin(title: str, text: str, **fields: Any) -> Bulletin:
    defaults = {
        "region": "undefined",
        "report_type": "undefined",
        "title": title,
        "date": PUBLISHED.date(),
        "published_time": PUBLISHED,
        "first_seen_at": PUBLISHED,
        "last_seen_at": PUBLISHED,
        "category": "marine",
        "text": f"{text}{ISSUE_LINE}",
        "link": "https://www.weather.gc.ca/marine",
        "weather_canada_id": title,
    }
    return Bulletin.objects.create(**{**defaults, **fields})


def repair(*args: str) -> str:
    output = StringIO()
    call_command("reinterpret_bulletins", *args, stdout=output)
    return output.getvalue()


class TestReinterpretBulletins(TestCase):
    def bad_wave_bulletin(self) -> Bulletin:

        return stored_bulletin(
            "Waves for Today - Eastern Lake Superior",
            "Waves 1 metre.",
            region="eastern_lake_superior",
            report_type="waves",
            peak_wave_height_m=2026.0,
        )

    def test_default_run__reports_changes_without_saving(self) -> None:
        bulletin = self.bad_wave_bulletin()

        output = repair()

        bulletin.refresh_from_db()
        self.assertEqual(bulletin.peak_wave_height_m, 2026.0)
        self.assertIn("Dry run", output)
        self.assertIn("peak_wave_height_m: 1", output)

    def test_apply__repairs_waves_wind_and_warnings(self) -> None:
        waves = self.bad_wave_bulletin()
        forecast = stored_bulletin(
            "Forecast for Today - Eastern Lake Superior",
            "Wind light becoming east 15 knots.",
            region="eastern_lake_superior",
            report_type="detailed",
            wind_direction="east",
            wind_speed_knots=15.0,
        )
        warning = stored_bulletin("STRONG WIND WARNING IN EFFECT, Lake Superior", "")

        repair("--apply")

        for bulletin in (waves, forecast, warning):
            bulletin.refresh_from_db()
        self.assertEqual(waves.peak_wave_height_m, 1.0)
        self.assertEqual(forecast.wind_state, "light")
        self.assertIsNone(forecast.wind_direction)
        self.assertIsNone(forecast.wind_speed_knots)
        self.assertEqual(warning.report_type, "STRONG_WIND_WARNING")
        self.assertEqual(warning.warning_status, "in_effect")
        self.assertEqual(warning.region, "whole_lake_superior")

    def test_apply__fills_in_peak_wind_for_stored_forecasts(self) -> None:
        forecast = stored_bulletin(
            "Forecast for Today - Eastern Lake Superior",
            "Wind south 15 knots increasing to south 25 near noon.",
            region="eastern_lake_superior",
            report_type="detailed",
            wind_state="reported",
            wind_direction="south",
            wind_speed_knots=15.0,
        )

        repair("--apply")

        forecast.refresh_from_db()
        self.assertEqual(forecast.peak_wind_speed_knots, 25.0)
        self.assertEqual(forecast.peak_wind_direction, "south")
        self.assertEqual(forecast.peak_wind_when, "near noon")

    def test_second_apply__changes_nothing(self) -> None:
        self.bad_wave_bulletin()
        repair("--apply")

        output = repair("--apply")

        self.assertIn("Rows to change: 0", output)

    def conflicting_bulletins(self) -> Bulletin:

        title = "STRONG WIND WARNING IN EFFECT, Eastern Lake Superior"
        old = stored_bulletin(title, "", region="eastern_lake_superior")
        stored_bulletin(
            title,
            "",
            region="eastern_lake_superior",
            report_type="STRONG_WIND_WARNING",
            warning_status="in_effect",
        )
        return old

    def test_conflict__is_listed_in_dry_run(self) -> None:
        self.conflicting_bulletins()

        output = repair()

        self.assertIn("Conflicts: 1", output)

    def test_conflict__aborts_apply_and_changes_nothing(self) -> None:
        old = self.conflicting_bulletins()
        waves = self.bad_wave_bulletin()

        with self.assertRaises(CommandError):
            repair("--apply")

        old.refresh_from_db()
        waves.refresh_from_db()
        self.assertEqual(old.report_type, "undefined")
        self.assertEqual(waves.peak_wave_height_m, 2026.0)
        self.assertEqual(Bulletin.objects.count(), 3)
