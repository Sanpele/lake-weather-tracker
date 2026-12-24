from collections import Counter
from datetime import UTC, datetime, timedelta

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

BEFORE = [("weather_tracker", "0012_rename_weatherreport_to_bulletin")]
AFTER = [("weather_tracker", "0013_feed_and_area")]
PUBLISHED = datetime(2026, 12, 19, 15, 30, tzinfo=UTC)

# (region before, title, Area after)
STORED = [
    ("western_lake_superior", "Forecast for Today - Western Lake Superior", "Western Lake Superior"),
    ("western_lake_superior", "Waves for Today - Western Lake Superior", "Western Lake Superior"),
    ("eastern_lake_superior", "Extended Forecast - Eastern Lake Superior", "Eastern Lake Superior"),
    ("eastern_lake_superior", "GALE WARNING IN EFFECT, Eastern Lake Superior", "Eastern Lake Superior"),
    ("whole_lake_superior", "STRONG WIND WARNING IN EFFECT, Lake Superior", "Lake Superior"),
    ("undefined", "Something unexpected", ""),
]  # fmt: skip


class TestFeedAndAreaMigration(TransactionTestCase):
    def tearDown(self) -> None:
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

    def test_stored_rows__get_superiors_feed_and_their_area_from_the_title(
        self,
    ) -> None:
        executor = MigrationExecutor(connection)
        executor.migrate(BEFORE)
        old_apps = executor.loader.project_state(BEFORE).apps
        for index, (region, title, _) in enumerate(STORED):
            # Spread out so no two rows share the old unique key
            published = PUBLISHED + timedelta(minutes=index)
            old_apps.get_model("weather_tracker", "Bulletin").objects.create(
                region=region,
                report_type="detailed",
                title=title,
                date=published.date(),
                published_time=published,
                first_seen_at=published,
                last_seen_at=published,
            )
        old_apps.get_model("weather_tracker", "FeedCheck").objects.create(
            checked_at=PUBLISHED, feed_updated_at=PUBLISHED
        )

        executor = MigrationExecutor(connection)
        executor.migrate(AFTER)
        new_apps = executor.loader.project_state(AFTER).apps
        Bulletin = new_apps.get_model("weather_tracker", "Bulletin")
        FeedCheck = new_apps.get_model("weather_tracker", "FeedCheck")

        self.assertEqual(
            sorted(Bulletin.objects.values_list("title", "area")),
            sorted((title, area) for _, title, area in STORED),
        )
        self.assertEqual(
            Counter(Bulletin.objects.values_list("area", flat=True)),
            Counter(area for _, _, area in STORED),
        )
        self.assertEqual(
            set(Bulletin.objects.values_list("feed", flat=True)), {"08500"}
        )
        self.assertEqual(FeedCheck.objects.get().feed, "08500")
