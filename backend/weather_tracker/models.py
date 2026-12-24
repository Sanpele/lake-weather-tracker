from enum import Enum

from django.db import models

from weather_tracker.interpretation.bulletins import (
    ReportType,
    WarningStatus,
    WindState,
)


def _choices(vocabulary: type[Enum]) -> list[tuple[str, str]]:

    return [(item.value, item.name.replace("_", " ").title()) for item in vocabulary]


class Category(models.TextChoices):
    MARINE = "marine"
    AIR_QUALITY = "air_quality"


class Bulletin(models.Model):
    """One Bulletin from a Feed, with the Conditions read from it."""

    # The Feed's code, and the Area as the title names it (ADR 0002)
    feed = models.CharField(max_length=10)
    area = models.CharField(max_length=100, blank=True, default="")
    report_type = models.CharField(max_length=40, choices=_choices(ReportType))
    title = models.CharField(max_length=255)
    date = models.DateField()
    published_time = models.DateTimeField()
    # Update times of the first and newest feeds this Bulletin appeared in
    first_seen_at = models.DateTimeField(db_index=True)
    last_seen_at = models.DateTimeField(db_index=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    text = models.TextField()

    # Blank for anything that is not a Marine warning, so it stays in the unique key
    warning_status = models.CharField(
        max_length=10, choices=_choices(WarningStatus), blank=True, default=""
    )

    # The Conditions read from the text (nullable because they depend on report_type)
    wind_state = models.CharField(
        max_length=10, choices=_choices(WindState), default=WindState.UNKNOWN.value
    )
    wind_direction = models.CharField(max_length=32, null=True, blank=True)
    wind_speed_knots = models.FloatField(null=True, blank=True)
    # The strongest wind stated anywhere in the forecast, and when it's stated for
    peak_wind_speed_knots = models.FloatField(null=True, blank=True)
    peak_wind_direction = models.CharField(max_length=32, null=True, blank=True)
    peak_wind_when = models.CharField(max_length=100, blank=True, default="")
    peak_wave_height_m = models.FloatField(null=True, blank=True)

    visibility_text = models.CharField(max_length=255, null=True, blank=True)

    link = models.URLField(max_length=255)
    weather_canada_id = models.CharField(max_length=255)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "feed",
                    "area",
                    "report_type",
                    "warning_status",
                    "published_time",
                ],
                name="unique_feed_area_type_status_published",
            )
        ]


class FeedCheck(models.Model):
    """One successful read and save of a Feed, whether or not it was new."""

    feed = models.CharField(max_length=10)
    checked_at = models.DateTimeField(db_index=True)
    # The feed's own update time, which often stays the same for hours
    feed_updated_at = models.DateTimeField()
