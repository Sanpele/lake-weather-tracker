from django.db import migrations

# Renames the table and three of its columns to the glossary's names (#100).
# On Postgres each rename only changes metadata, so it's instant.


class Migration(migrations.Migration):

    dependencies = [
        ("weather_tracker", "0011_index_feed_times"),
    ]

    operations = [
        migrations.RenameModel(old_name="WeatherReport", new_name="Bulletin"),
        migrations.RenameField(
            model_name="bulletin",
            old_name="updated_time",
            new_name="first_seen_at",
        ),
        migrations.RenameField(
            model_name="bulletin",
            old_name="summary",
            new_name="text",
        ),
        migrations.RenameField(
            model_name="bulletin",
            old_name="max_wave_height_m",
            new_name="peak_wave_height_m",
        ),
    ]
