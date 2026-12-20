import os
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

APP = Path(settings.BASE_DIR)
SCRIPT = APP / "scripts" / "deploy.sh"

WORKON = "workon lake"
PIP = f"pip install -r {APP}/requirements.txt"
BACKUP = f"python -u {APP}/manage.py backup_db"
MIGRATE = f"python -u {APP}/manage.py migrate"

# Each fake records its call, then fails if FAKE_FAIL appears in it
FAKE_COMMAND = """#!/bin/sh
echo "$(basename "$0") $*" >> "$DEPLOY_LOG"
case "$(basename "$0") $*" in *"$FAKE_FAIL"*) exit 1 ;; esac
"""

# Like the real virtualenvwrapper, workon runs commands that fail along the way
FAKE_VIRTUALENVWRAPPER = """
workon() {
    false
    echo "workon $*" >> "$DEPLOY_LOG"
    case "workon $*" in *"$FAKE_FAIL"*) return 1 ;; esac
}
"""


class TestDeployScript(SimpleTestCase):
    """Runs the real script with fake virtualenvwrapper, pip and python."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        for name in ("pip", "python"):
            fake = bin_dir / name
            fake.write_text(FAKE_COMMAND)
            fake.chmod(0o755)
        (bin_dir / "virtualenvwrapper.sh").write_text(FAKE_VIRTUALENVWRAPPER)

        # Only system tools besides the fakes, so a real virtualenvwrapper can't be found
        self.path = os.pathsep.join([str(bin_dir), "/usr/bin", "/bin"])
        self.log = self.tmp / "deploy.log"
        self.wsgi_file = self.tmp / "wsgi.py"

    def deploy(self, fail: str = "") -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT)],
            env={
                **os.environ,
                "PATH": self.path,
                "DEPLOY_LOG": str(self.log),
                # Never empty, since an empty pattern matches every call
                "FAKE_FAIL": fail or "nothing fails",
                "WSGI_FILE": str(self.wsgi_file),
            },
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

    def calls(self) -> list[str]:
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_deploy__backs_up_before_migrating_then_reloads(self) -> None:
        result = self.deploy()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [WORKON, PIP, BACKUP, MIGRATE])
        self.assertTrue(self.wsgi_file.exists())

    def test_failed_step__stops_the_deploy_before_the_reload(self) -> None:
        steps = [WORKON, PIP, BACKUP, MIGRATE]
        for failing, step in enumerate(steps):
            with self.subTest(step=step):
                self.log.unlink(missing_ok=True)

                result = self.deploy(fail=step)

                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.calls(), steps[: failing + 1])
                self.assertFalse(self.wsgi_file.exists())

    def test_missing_virtualenvwrapper__stops_the_deploy(self) -> None:
        (self.tmp / "bin" / "virtualenvwrapper.sh").unlink()

        result = self.deploy()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Could not activate the lake virtualenv", result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.wsgi_file.exists())
