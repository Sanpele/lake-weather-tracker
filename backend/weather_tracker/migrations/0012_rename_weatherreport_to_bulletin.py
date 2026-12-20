from django.db import migrations, models

# Renames the model and three fields in the code only. The table and its columns
# keep their names, so the database is untouched (#100).


class Migration(migrations.Migration):

    dependencies = [
        ("weather_tracker", "0011_index_feed_times"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.AlterModelTable(
                    name="weatherreport",
                    table="weather_tracker_weatherreport",
                ),
                migrations.RenameModel(old_name="WeatherReport", new_name="Bulletin"),
                migrations.RenameField(
                    model_name="bulletin",
                    old_name="updated_time",
                    new_name="first_seen_at",
                ),
                migrations.AlterField(
                    model_name="bulletin",
                    name="first_seen_at",
                    field=models.DateTimeField(db_column="updated_time", db_index=True),
                ),
                migrations.RenameField(
                    model_name="bulletin",
                    old_name="summary",
                    new_name="text",
                ),
                migrations.AlterField(
                    model_name="bulletin",
                    name="text",
                    field=models.TextField(db_column="summary"),
                ),
                migrations.RenameField(
                    model_name="bulletin",
                    old_name="max_wave_height_m",
                    new_name="peak_wave_height_m",
                ),
                migrations.AlterField(
                    model_name="bulletin",
                    name="peak_wave_height_m",
                    field=models.FloatField(
                        blank=True, db_column="max_wave_height_m", null=True
                    ),
                ),
            ],
            database_operations=[],
        ),
    ]
