"""
Rebuild each stored Bulletin's Conditions from its title and text.

Reports what would change by default:
  python manage.py reinterpret_bulletins

Saves the changes in one transaction, or aborts on any conflict:
  python manage.py reinterpret_bulletins --apply
"""

from collections import Counter, defaultdict
from datetime import datetime
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.db import transaction

from weather_tracker.feed.parse import stored_fields
from weather_tracker.interpretation.bulletins import interpret_bulletin
from weather_tracker.models import Bulletin

SAMPLES_PER_FIELD = 3

# Bulletins sharing a Feed, Area, type, warning status and publish time
ReportKey = tuple[str, str, str, str | None, datetime]
Plan = tuple[
    list[Bulletin],
    Counter[str],
    defaultdict[str, list[str]],
    defaultdict[ReportKey, list[int]],
]


class Command(BaseCommand):
    help = "Rebuild parsed fields from stored Bulletins. Dry run unless --apply."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Save the changes. Without this, only report them.",
        )

    def handle(self, *args: Any, **options: Any) -> None:

        apply_changes = options["apply"]

        with transaction.atomic():
            bulletins = Bulletin.objects.order_by("id")
            if apply_changes:
                bulletins = bulletins.select_for_update()
            bulletins = list(bulletins)

            changed, field_counts, samples, rows_by_key = self._plan(bulletins)
            conflicts = {k: ids for k, ids in rows_by_key.items() if len(ids) > 1}
            self._report(bulletins, changed, field_counts, samples, conflicts)

            if not apply_changes:
                self.stdout.write("Dry run: nothing was saved.")
                return
            if conflicts:
                raise CommandError(
                    "Aborted because of conflicts. Nothing was saved or deleted."
                )
            if changed:
                Bulletin.objects.bulk_update(
                    changed, fields=sorted(field_counts), batch_size=500
                )

        self.stdout.write(self.style.SUCCESS(f"Saved {len(changed)} rows."))

    @staticmethod
    def _plan(bulletins: list[Bulletin]) -> Plan:
        changed: list[Bulletin] = []
        field_counts: Counter[str] = Counter()
        samples: defaultdict[str, list[str]] = defaultdict(list)
        rows_by_key: defaultdict[ReportKey, list[int]] = defaultdict(list)

        for bulletin in bulletins:
            fields = stored_fields(interpret_bulletin(bulletin.title, bulletin.text))
            differences = {
                name: (getattr(bulletin, name), value)
                for name, value in fields.items()
                if getattr(bulletin, name) != value
            }
            for name, (old, new) in differences.items():
                field_counts[name] += 1
                if len(samples[name]) < SAMPLES_PER_FIELD:
                    samples[name].append(f"id {bulletin.id}: {old!r} -> {new!r}")
                setattr(bulletin, name, new)
            if differences:
                changed.append(bulletin)

            key = (
                bulletin.feed,
                bulletin.area,
                bulletin.report_type,
                bulletin.warning_status,
                bulletin.published_time,
            )
            rows_by_key[key].append(bulletin.id)

        return changed, field_counts, samples, rows_by_key

    def _report(
        self,
        bulletins: list[Bulletin],
        changed: list[Bulletin],
        field_counts: Counter[str],
        samples: dict[str, list[str]],
        conflicts: dict[ReportKey, list[int]],
    ) -> None:

        self.stdout.write(f"Rows scanned: {len(bulletins)}")
        self.stdout.write(f"Rows to change: {len(changed)}")
        for name, count in sorted(field_counts.items()):
            self.stdout.write(f"  {name}: {count}")
            for sample in samples[name]:
                self.stdout.write(f"    {sample}")

        self.stdout.write(f"Conflicts: {len(conflicts)}")
        for (feed, area, report_type, status, published), ids in conflicts.items():
            self.stdout.write(
                f"  {feed} {area or '-'} {report_type} {status or '-'} {published}:"
                f" rows {ids}"
            )
