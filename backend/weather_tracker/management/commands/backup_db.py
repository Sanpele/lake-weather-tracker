"""
Back up the PostgreSQL database with pg_dump. scripts/deploy.sh runs this
before migrating. See docs/deploy-backups.md.

  python manage.py backup_db
  python manage.py backup_db --dir ~/db_backups --keep 10
"""

import os
import shutil
import subprocess
from argparse import ArgumentParser
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

DEFAULT_DIR = Path.home() / "db_backups"
DEFAULT_KEEP = 10
SUFFIX = ".dump"


class Command(BaseCommand):
    help = "Back up the database with pg_dump, keeping the newest backups."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--dir",
            type=Path,
            default=DEFAULT_DIR,
            help=f"Where backups go. Default: {DEFAULT_DIR}",
        )
        parser.add_argument(
            "--keep",
            type=int,
            default=DEFAULT_KEEP,
            help=f"How many backups to keep. Default: {DEFAULT_KEEP}",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        database = settings.DATABASES["default"]
        if "postgresql" not in database["ENGINE"]:
            raise CommandError(
                f"backup_db only supports PostgreSQL, not {database['ENGINE']}."
            )
        if options["keep"] < 1:
            raise CommandError("--keep must be at least 1.")
        if shutil.which("pg_dump") is None:
            raise CommandError("pg_dump was not found on PATH.")

        backup_dir = options["dir"].expanduser()
        backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
        backup = backup_dir / f"{database['NAME']}-{stamp}{SUFFIX}"
        # Written under another name first, so a failed dump never counts as a backup
        partial = backup.with_suffix(".partial")

        try:
            result = subprocess.run(
                _pg_dump_args(database, partial),
                env=_pg_env(database),
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode != 0:
                raise CommandError(
                    f"pg_dump failed, so nothing was backed up:\n{result.stderr}"
                )
            partial.rename(backup)
        finally:
            partial.unlink(missing_ok=True)

        removed = _remove_oldest(backup_dir, database["NAME"], options["keep"])
        self.stdout.write(self.style.SUCCESS(f"Backed up the database to {backup}"))
        for old in removed:
            self.stdout.write(f"Removed old backup {old}")


def _pg_dump_args(database: dict[str, Any], output: Path) -> list[str]:
    args = ["pg_dump", "--format=custom", "--no-password", f"--file={output}"]
    for option, key in (("--host", "HOST"), ("--port", "PORT"), ("--username", "USER")):
        if database.get(key):
            args.append(f"{option}={database[key]}")
    args.append(database["NAME"])
    return args


def _pg_env(database: dict[str, Any]) -> dict[str, str]:
    # The password goes through the environment to keep it out of the process list
    env = os.environ.copy()
    if database.get("PASSWORD"):
        env["PGPASSWORD"] = str(database["PASSWORD"])
    sslmode = database.get("OPTIONS", {}).get("sslmode")
    if sslmode:
        env["PGSSLMODE"] = sslmode
    return env


def _remove_oldest(backup_dir: Path, name: str, keep: int) -> list[Path]:

    # Timestamps in the names sort in time order
    backups = sorted(backup_dir.glob(f"{name}-*{SUFFIX}"))
    old = backups[:-keep]
    for backup in old:
        backup.unlink()
    return old
