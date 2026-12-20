import ast
from pathlib import Path

from django.test import SimpleTestCase

INTERPRETATION = Path(__file__).resolve().parents[2] / "interpretation"

# Interpretation reads Bulletin wording only. Fetching, storing and serving
# Bulletins belong to the feed and api packages.
FORBIDDEN = (
    "django",
    "rest_framework",
    "xmltodict",
    "requests",
    "weather_tracker.models",
    "weather_tracker.feed",
    "weather_tracker.api",
)


class TestNoFrameworkImports(SimpleTestCase):
    def test_interpretation__imports_no_django_xml_or_other_packages(self) -> None:
        modules = sorted(INTERPRETATION.glob("*.py"))
        self.assertTrue(modules)
        for module in modules:
            with self.subTest(module=module.name):
                imported = set()
                for node in ast.walk(ast.parse(module.read_text())):
                    if isinstance(node, ast.Import):
                        imported.update(alias.name for alias in node.names)
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        imported.add(node.module)

                forbidden = {
                    name
                    for name in imported
                    if any(name == f or name.startswith(f"{f}.") for f in FORBIDDEN)
                }
                self.assertEqual(forbidden, set())
