import re

from django.db import migrations, models

# Every row so far came from Lake Superior's Feed (ADR 0002, #67)
LAKE_SUPERIOR = "08500"

# A frozen copy of the title reader, so later changes to it can't change this
_WARNING_TITLE_RE = re.compile(
    r"^\s*(STRONG WIND|GALE|STORM|SQUALL|ICE PRESSURE|FREEZING SPRAY)"
    r"\s+(WARNING|WATCH)\s+(IN EFFECT|ENDED)\b",
    re.IGNORECASE,
)


def read_area(title: str) -> str:
    if warning := _WARNING_TITLE_RE.match(title):
        return title[warning.end() :].lstrip(" ,").strip()
    _, separator, area = title.partition(" - ")
    return area.strip() if separator else ""


def fill_areas_from_titles(apps, schema_editor):
    Bulletin = apps.get_model("weather_tracker", "Bulletin")
    bulletins = list(Bulletin.objects.only("id", "title"))
    for bulletin in bulletins:
        bulletin.area = read_area(bulletin.title)
    Bulletin.objects.bulk_update(bulletins, ["area"], batch_size=500)


class Migration(migrations.Migration):

    dependencies = [
        ("weather_tracker", "0012_rename_weatherreport_to_bulletin"),
    ]

    operations = [
        migrations.AddField(
            model_name="bulletin",
            name="feed",
            field=models.CharField(default=LAKE_SUPERIOR, max_length=10),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="feedcheck",
            name="feed",
            field=models.CharField(default=LAKE_SUPERIOR, max_length=10),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="bulletin",
            name="area",
            field=models.CharField(blank=True, default="", max_length=100),
        ),
        migrations.RunPython(fill_areas_from_titles, migrations.RunPython.noop),
        migrations.RemoveConstraint(
            model_name="bulletin",
            name="unique_region_type_status_published",
        ),
        migrations.RemoveField(model_name="bulletin", name="region"),
        migrations.AddConstraint(
            model_name="bulletin",
            constraint=models.UniqueConstraint(
                fields=(
                    "feed",
                    "area",
                    "report_type",
                    "warning_status",
                    "published_time",
                ),
                name="unique_feed_area_type_status_published",
            ),
        ),
    ]
