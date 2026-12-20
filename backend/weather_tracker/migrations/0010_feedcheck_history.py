from django.db import migrations, models


def restart_history_from_the_last_check(apps, schema_editor):
    """Re-insert the single row that was always saved as pk 1.

    Saving an explicit pk never advanced the Postgres id sequence, so without
    this the first new check would also be given id 1 and fail to save.
    """
    FeedCheck = apps.get_model("weather_tracker", "FeedCheck")
    WeatherReport = apps.get_model("weather_tracker", "WeatherReport")
    last_check = FeedCheck.objects.order_by("-checked_at").first()
    newest_feed = WeatherReport.objects.aggregate(newest=models.Max("last_seen_at"))[
        "newest"
    ]
    FeedCheck.objects.all().delete()
    if last_check and newest_feed:
        FeedCheck.objects.create(
            checked_at=last_check.checked_at, feed_updated_at=newest_feed
        )


class Migration(migrations.Migration):

    dependencies = [
        ("weather_tracker", "0009_weatherreport_peak_wind"),
    ]

    operations = [
        migrations.AddField(
            model_name="feedcheck",
            name="feed_updated_at",
            field=models.DateTimeField(null=True),
        ),
        migrations.RunPython(
            restart_history_from_the_last_check, migrations.RunPython.noop
        ),
        migrations.AlterField(
            model_name="feedcheck",
            name="feed_updated_at",
            field=models.DateTimeField(),
        ),
        migrations.AlterField(
            model_name="feedcheck",
            name="checked_at",
            field=models.DateTimeField(db_index=True),
        ),
    ]
