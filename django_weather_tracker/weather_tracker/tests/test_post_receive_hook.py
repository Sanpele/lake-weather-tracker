import os
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

HOOK = Path(settings.BASE_DIR) / "scripts" / "post-receive"

# Stands in for deploy.sh, and says which folder it ran from
FAKE_DEPLOY = 'echo "deployed from $(basename "$(dirname "$(dirname "$0")")")"\n'


class TestPostReceiveHook(SimpleTestCase):
    """Runs the real hook in a bare repo, deploying into a temporary folder."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.bare = self.tmp / "site.git"
        self.site = self.tmp / "site"
        self.git("init", "--bare", "--quiet", "--initial-branch=main", str(self.bare))

    def git(self, *args: str, cwd: Path | None = None) -> None:
        subprocess.run(
            ["git", *args],
            cwd=cwd,
            env={
                **os.environ,
                "GIT_AUTHOR_NAME": "Test",
                "GIT_AUTHOR_EMAIL": "test@example.com",
                "GIT_COMMITTER_NAME": "Test",
                "GIT_COMMITTER_EMAIL": "test@example.com",
            },
            check=True,
            capture_output=True,
        )

    def push_layout(self, folder: str) -> None:
        """Push a commit whose deploy script is in the given folder."""
        work = self.tmp / "work"
        if not work.exists():
            self.git("clone", "--quiet", str(self.bare), str(work))
        for script in work.glob("*/scripts/deploy.sh"):
            self.git("rm", "--quiet", str(script.relative_to(work)), cwd=work)
        script = work / folder / "scripts" / "deploy.sh"
        script.parent.mkdir(parents=True, exist_ok=True)
        script.write_text(FAKE_DEPLOY)
        self.git("add", ".", cwd=work)
        self.git("commit", "--quiet", "-m", folder, cwd=work)
        self.git("push", "--quiet", "origin", "HEAD:main", cwd=work)

    def run_hook(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(HOOK)],
            cwd=self.bare,
            env={**os.environ, "GIT_DIR": str(self.bare), "SITE": str(self.site)},
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

    def test_old_layout__runs_deploy_from_django_weather_tracker(self) -> None:
        self.push_layout("django_weather_tracker")

        result = self.run_hook()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "deployed from django_weather_tracker\n")

    def test_new_layout__runs_deploy_from_backend(self) -> None:
        self.push_layout("backend")

        result = self.run_hook()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "deployed from backend\n")

    def test_switch_to_new_layout__runs_deploy_from_backend(self) -> None:
        self.push_layout("django_weather_tracker")
        self.run_hook()
        # Like the server's .env and logs, which the checkout leaves behind
        (self.site / "django_weather_tracker" / "django.log").write_text("")
        self.push_layout("backend")

        result = self.run_hook()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "deployed from backend\n")

    def test_no_deploy_script__exits_with_an_error(self) -> None:
        self.push_layout("elsewhere")

        result = self.run_hook()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No deploy.sh", result.stderr)
