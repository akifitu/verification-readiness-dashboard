"""Regression tests for the Verification Readiness Dashboard project."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
import shutil
import tempfile
import unittest

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from verification_dashboard.cli import run
from verification_dashboard.data import load_dataset
from verification_dashboard.readiness import build_readiness_report


DATA_DIR = ROOT / "data"


class DashboardTests(unittest.TestCase):
    def test_clean_dataset_passes(self) -> None:
        result = build_readiness_report(load_dataset(DATA_DIR), date.fromisoformat("2026-04-07"))
        self.assertEqual(result.errors, [])
        self.assertEqual(result.summary["blocked_cases"], 2)
        self.assertEqual(result.summary["overdue_cases"], 3)

    def test_closed_case_without_evidence_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            sandbox = Path(temp_dir) / "data"
            shutil.copytree(DATA_DIR, sandbox)
            case_path = sandbox / "verification_cases.csv"
            with case_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            rows[0]["evidence_id"] = ""
            with case_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            result = build_readiness_report(load_dataset(sandbox), date.fromisoformat("2026-04-07"))
            self.assertTrue(
                any("closed verification case must reference evidence" in message for message in result.errors)
            )

    def test_cli_exports_dashboard_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            export_dir = Path(temp_dir) / "reports"
            exit_code = run(
                [
                    "dashboard",
                    "--data-dir",
                    str(DATA_DIR),
                    "--export-dir",
                    str(export_dir),
                    "--today",
                    "2026-04-07",
                ]
            )
            self.assertEqual(exit_code, 0)
            self.assertTrue((export_dir / "dashboard.html").exists())
            self.assertTrue((export_dir / "readiness-summary.md").exists())
            self.assertTrue((export_dir / "subsystem-metrics.csv").exists())
            self.assertTrue((export_dir / "open-items.csv").exists())


if __name__ == "__main__":
    unittest.main()
