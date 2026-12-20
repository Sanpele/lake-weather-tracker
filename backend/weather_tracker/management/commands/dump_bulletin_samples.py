"""
Export sample Bulletin texts by report_type.

Use this to share examples for interpreting Bulletins:
  python manage.py dump_bulletin_samples --output bulletin_samples.json
  python manage.py dump_bulletin_samples --max-per-type 5 --output samples.json

Then provide the generated JSON (or paste samples per type) so parsers can be implemented.
"""

import json
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandParser

from weather_tracker.models import Bulletin


class Command(BaseCommand):
    help = "Dump sample Bulletin texts from the DB, grouped by report_type, for parser development."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--output",
            "-o",
            type=str,
            default="bulletin_samples.json",
            help="Output JSON file path (default: bulletin_samples.json)",
        )
        parser.add_argument(
            "--max-per-type",
            "-n",
            type=int,
            default=15,
            help="Max number of sample texts per report_type (default: 15)",
        )
        parser.add_argument(
            "--dedupe",
            action="store_true",
            help="Only include unique texts per type (no exact duplicates).",
        )

    def handle(self, *args: Any, **options: Any) -> None:

        output_path = Path(options["output"])
        max_per_type = options["max_per_type"]
        dedupe = options["dedupe"]

        by_type = {}
        for bulletin in Bulletin.objects.all().order_by(
            "report_type", "published_time"
        ):
            rtype = bulletin.report_type
            if rtype not in by_type:
                by_type[rtype] = []
            if len(by_type[rtype]) >= max_per_type:
                continue
            raw = (bulletin.text or "").strip()
            if not raw:
                continue
            if dedupe and raw in (s for s in by_type[rtype]):
                continue
            by_type[rtype].append(raw)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(by_type, f, indent=2, ensure_ascii=False)

        total = sum(len(v) for v in by_type.values())
        self.stdout.write(
            self.style.SUCCESS(
                f"Wrote {total} samples for {len(by_type)} bulletin types to {output_path}"
            )
        )
        for rtype, samples in sorted(by_type.items()):
            self.stdout.write(f"  {rtype}: {len(samples)} samples")
