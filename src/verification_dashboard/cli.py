"""CLI for the Verification Readiness Dashboard project."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
from typing import Sequence

from .data import load_dataset
from .export import export_dashboard
from .readiness import build_readiness_report


def build_parser() -> argparse.ArgumentParser:
    """Build the command line parser."""
    parser = argparse.ArgumentParser(
        prog="verification-dashboard",
        description="Validate verification readiness data and export a static dashboard.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    dashboard_parser = subparsers.add_parser("dashboard", help="Build the verification readiness dashboard.")
    dashboard_parser.add_argument("--data-dir", default="data", help="Directory containing source CSV files.")
    dashboard_parser.add_argument("--export-dir", help="Directory where report artifacts should be written.")
    dashboard_parser.add_argument(
        "--today",
        default=date.today().isoformat(),
        help="Review date in YYYY-MM-DD format used for overdue calculations.",
    )
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "dashboard":
        review_date = date.fromisoformat(args.today)
        dataset = load_dataset(Path(args.data_dir))
        result = build_readiness_report(dataset, review_date)
        _print_summary(result, args.today)
        if args.export_dir:
            export_dashboard(result, Path(args.export_dir), args.today)
            print(f"Dashboard exported to: {args.export_dir}")
        return 1 if result.errors else 0

    parser.error("Unknown command.")
    return 2


def _print_summary(result, review_date: str) -> None:
    summary = result.summary
    print("Readiness summary")
    print(f"  Review date: {review_date}")
    print(f"  Requirements: {summary['total_requirements']}")
    print(f"  Closed requirements: {summary['closed_requirements']}")
    print(f"  In-work requirements: {summary['in_work_requirements']}")
    print(f"  Blocked requirements: {summary['blocked_requirements']}")
    print(f"  Planned requirements: {summary['planned_requirements']}")
    print(f"  Overall readiness: {summary['readiness_percent']}%")
    print(f"  Verification cases: {summary['total_cases']}")
    print(f"  Blocked cases: {summary['blocked_cases']}")
    print(f"  Overdue cases: {summary['overdue_cases']}")
    print(f"  Approved evidence: {summary['approved_evidence']}")
    if result.errors:
        print("Validation errors:")
        for message in result.errors:
            print(f"  - {message}")
    if result.warnings:
        print("Validation warnings:")
        for message in result.warnings:
            print(f"  - {message}")


if __name__ == "__main__":
    raise SystemExit(run())

