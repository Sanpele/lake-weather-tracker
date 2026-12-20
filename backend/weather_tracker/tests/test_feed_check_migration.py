from datetime import UTC, datetime

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

BEFORE = [("weather_tracker", "0009_weatherreport_peak_wind")]
AFTER = [("weather_tracker", "0010_feedcheck_history")]
CHECKED_AT = datetime(2026, 12, 19, 22, 0, tzinfo=UTC)
FEED_UPDATED_AT = datetime(2026, 12, 19, 15, 27, 47, tzinfo=UTC)


class TestFeedCheckMigration(TransactionTestCase):
    def tearDown(self) -> None:
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

    def test_last_check__is_kept_and_new_checks_can_follow_it(self) -> None:
        executor = MigrationExecutor(connection)
        executor.migrate(BEFORE)
        old_apps = executor.loader.project_state(BEFORE).apps
        old_apps.get_model("weather_tracker", "FeedCheck").objects.update_or_create(
            pk=1, defaults={"checked_at": CHECKED_AT}
        )
        old_apps.get_model("weather_tracker", "WeatherReport").objects.create(
            region="western",
            report_type="DETAILED",
            date=FEED_UPDATED_AT.date(),
            published_time=FEED_UPDATED_AT,
            updated_time=FEED_UPDATED_AT,
            last_seen_at=FEED_UPDATED_AT,
        )

        executor = MigrationExecutor(connection)
        executor.migrate(AFTER)
        new_apps = executor.loader.project_state(AFTER).apps
        FeedCheck = new_apps.get_model("weather_tracker", "FeedCheck")
        kept = FeedCheck.objects.get()
        FeedCheck.objects.create(checked_at=CHECKED_AT, feed_updated_at=FEED_UPDATED_AT)

        self.assertEqual(kept.checked_at, CHECKED_AT)
        self.assertEqual(kept.feed_updated_at, FEED_UPDATED_AT)
        self.assertEqual(FeedCheck.objects.count(), 2)
