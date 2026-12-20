import os
import shutil
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

from django.conf import settings
from django.test import SimpleTestCase

SCRIPT = Path(settings.BASE_DIR) / "scripts" / "scrape.sh"
SCRAPE = ("POST", "/weather/", "Bearer secret")
PING = ("GET", "/ping", None)


class TestScrapeScript(SimpleTestCase):
    """Runs the real script against a local server standing in for both sites."""

    def setUp(self) -> None:
        self.requests: list[tuple[str, str, str | None]] = []
        self.scrape_status = 200
        test = self

        class Handler(BaseHTTPRequestHandler):
            def respond(self) -> None:
                test.requests.append(
                    (self.command, self.path, self.headers["Authorization"])
                )
                is_scrape = self.path == "/weather/"
                self.send_response(test.scrape_status if is_scrape else 200)
                self.end_headers()

            do_GET = do_POST = respond

            def log_message(self, *args: object) -> None:
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        Thread(target=server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{server.server_port}"

        # A copy of the script in a repo of its own, so it reads a test .env
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.project = self.root / "app"
        (self.project / "scripts").mkdir(parents=True)
        shutil.copy(SCRIPT, self.project / "scripts")

    def run_script(
        self, *env_lines: str, env_dir: Path | None = None
    ) -> subprocess.CompletedProcess[str]:
        env_dir = env_dir or self.root
        (env_dir / ".env").write_text("\n".join(env_lines) + "\n")
        return subprocess.run(
            ["bash", str(self.project / "scripts" / "scrape.sh")],
            env={**os.environ, "SCRAPE_URL": f"{self.url}/weather/"},
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

    def test_successful_scrape__pings_the_monitor(self) -> None:
        result = self.run_script(
            "SCRAPE_TOKEN=secret", f"HEALTHCHECK_URL={self.url}/ping"
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.requests, [SCRAPE, PING])

    def test_failed_scrape__exits_with_an_error_and_does_not_ping(self) -> None:
        for status in (403, 502, 503):
            with self.subTest(status=status):
                self.requests.clear()
                self.scrape_status = status

                result = self.run_script(
                    "SCRAPE_TOKEN=secret", f"HEALTHCHECK_URL={self.url}/ping"
                )

                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.requests, [SCRAPE])

    def test_no_monitor_url__still_scrapes_then_exits_with_an_error(self) -> None:
        result = self.run_script("SCRAPE_TOKEN=secret")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HEALTHCHECK_URL is not set", result.stderr)
        self.assertEqual(self.requests, [SCRAPE])

    def test_no_token__exits_with_an_error_without_scraping(self) -> None:
        result = self.run_script(f"HEALTHCHECK_URL={self.url}/ping")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SCRAPE_TOKEN is not set", result.stderr)
        self.assertEqual(self.requests, [])

    def test_env_in_the_app_folder__is_still_read(self) -> None:
        result = self.run_script(
            "SCRAPE_TOKEN=secret",
            f"HEALTHCHECK_URL={self.url}/ping",
            env_dir=self.project,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.requests, [SCRAPE, PING])

    def test_no_env_file__exits_with_an_error_without_scraping(self) -> None:
        result = subprocess.run(
            ["bash", str(self.project / "scripts" / "scrape.sh")],
            env={**os.environ, "SCRAPE_URL": f"{self.url}/weather/"},
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.requests, [])
