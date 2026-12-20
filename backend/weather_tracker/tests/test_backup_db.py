import json
import os
import tempfile
from io import StringIO
from pathlib import Path
from typing import Any
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, override_settings

POSTGRES = {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": "weather",
    "USER": "hpseven",
    "PASSWORD": "s3cret",
    "HOST": "db.example.com",
    "PORT": 10123,
    "OPTIONS": {"sslmode": "require"},
}

# Stands in for pg_dump: records its arguments and environment, then writes
# the file it was given, or fails when FAKE_PG_DUMP_FAIL is set.
FAKE_PG_DUMP = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["FAKE_PG_DUMP_LOG"], "w") as log:
    json.dump({"args": sys.argv[1:], "env": dict(os.environ)}, log)
output = next(a for a in sys.argv if a.startswith("--file=")).split("=", 1)[1]
with open(output, "w") as dump:
    dump.write("partial dump")
if os.environ.get("FAKE_PG_DUMP_FAIL"):
    sys.stderr.write("server version mismatch")
    sys.exit(1)
"""


@override_settings(DATABASES={"default": POSTGRES})
class TestBackupDb(SimpleTestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.backup_dir = self.tmp / "backups"

        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        pg_dump = bin_dir / "pg_dump"
        pg_dump.write_text(FAKE_PG_DUMP)
        pg_dump.chmod(0o755)

        self.log = self.tmp / "pg_dump.json"
        env = mock.patch.dict(
            os.environ,
            {
                "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
                "FAKE_PG_DUMP_LOG": str(self.log),
            },
        )
        env.start()
        self.addCleanup(env.stop)

    def backup(self, *args: str) -> str:
        output = StringIO()
        call_command("backup_db", "--dir", str(self.backup_dir), *args, stdout=output)
        return output.getvalue()

    def backups(self) -> list[str]:
        return sorted(p.name for p in self.backup_dir.iterdir())

    def pg_dump_call(self) -> dict[str, Any]:
        return json.loads(self.log.read_text())

    def test_backup__dumps_the_database_to_a_timestamped_file(self) -> None:
        output = self.backup()

        [backup] = self.backups()
        self.assertRegex(backup, r"^weather-\d{8}T\d{12}Z\.dump$")
        self.assertIn(backup, output)
        args = self.pg_dump_call()["args"]
        self.assertIn("--format=custom", args)
        self.assertIn("--host=db.example.com", args)
        self.assertIn("--port=10123", args)
        self.assertIn("--username=hpseven", args)
        self.assertEqual(args[-1], "weather")

    def test_backup__passes_the_password_and_ssl_mode_outside_the_arguments(
        self,
    ) -> None:
        self.backup()

        call = self.pg_dump_call()
        self.assertEqual(call["env"]["PGPASSWORD"], "s3cret")
        self.assertEqual(call["env"]["PGSSLMODE"], "require")
        self.assertNotIn("s3cret", " ".join(call["args"]))

    def test_failed_dump__raises_and_leaves_no_file(self) -> None:
        with (
            mock.patch.dict(os.environ, {"FAKE_PG_DUMP_FAIL": "1"}),
            self.assertRaisesRegex(CommandError, "server version mismatch"),
        ):
            self.backup()

        self.assertEqual(self.backups(), [])

    def test_failed_dump__keeps_earlier_backups(self) -> None:
        self.backup_dir.mkdir()
        earlier = [f"weather-2026010{n}T000000000000Z.dump" for n in range(1, 4)]
        for name in earlier:
            (self.backup_dir / name).write_text("good dump")

        with (
            mock.patch.dict(os.environ, {"FAKE_PG_DUMP_FAIL": "1"}),
            self.assertRaises(CommandError),
        ):
            self.backup("--keep", "1")

        self.assertEqual(self.backups(), earlier)

    def test_keep__removes_the_oldest_backups(self) -> None:
        self.backup_dir.mkdir()
        for n in range(1, 4):
            (self.backup_dir / f"weather-2026010{n}T000000000000Z.dump").touch()
        unrelated = self.backup_dir / "notes.txt"
        unrelated.touch()

        self.backup("--keep", "2")

        backups = self.backups()
        self.assertEqual(len(backups), 3)
        self.assertIn("notes.txt", backups)
        self.assertIn("weather-20260103T000000000000Z.dump", backups)
        self.assertNotIn("weather-20260102T000000000000Z.dump", backups)

    def test_keep__must_be_at_least_one(self) -> None:
        with self.assertRaisesRegex(CommandError, "at least 1"):
            self.backup("--keep", "0")

    def test_missing_pg_dump__raises(self) -> None:
        with (
            mock.patch.dict(os.environ, {"PATH": str(self.tmp / "empty")}),
            self.assertRaisesRegex(CommandError, "pg_dump was not found"),
        ):
            self.backup()

    @override_settings(
        DATABASES={
            "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": "db.sqlite3"}
        }
    )
    def test_other_databases__are_refused(self) -> None:
        with self.assertRaisesRegex(CommandError, "only supports PostgreSQL"):
            self.backup()

        self.assertFalse(self.log.exists())
