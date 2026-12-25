import tempfile
import unittest
from pathlib import Path

from contribmap.audit import audit_repository


class AuditTests(unittest.TestCase):
    def test_detects_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = audit_repository(tmp)
            statuses = {item["key"]: item["status"] for item in report["findings"]}
            self.assertEqual(statuses["readme_intro"], "missing")
            self.assertEqual(statuses["license"], "missing")
            self.assertEqual(statuses["contributing"], "missing")

    def test_detects_basic_project_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Demo Project\n\nA useful example project with enough descriptive text.\n\n"
                "## Installation\nRun setup.\n\n## Usage\nSee this example.\n",
                encoding="utf-8",
            )
            (root / "LICENSE").write_text("MIT License", encoding="utf-8")
            (root / "CONTRIBUTING.md").write_text("# Contributing", encoding="utf-8")
            report = audit_repository(root)
            statuses = {item["key"]: item["status"] for item in report["findings"]}
            self.assertEqual(statuses["readme_intro"], "passed")
            self.assertEqual(statuses["license"], "passed")
            self.assertEqual(statuses["contributing"], "passed")


if __name__ == "__main__":
    unittest.main()
