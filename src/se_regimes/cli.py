"""cli.py - Command-line interface for se_regimes.

Run with:

# evaluate cases, write reports/stress_report.md
uv run python -m se_regimes report

# optional explicit paths
uv run python -m se_regimes report --cases cases/ --report reports/stress_report.md

# list data artifacts and all 9 regimes
uv run python -m se_regimes show

# optional individually
uv run python -m se_regimes show --kind regimes
uv run python -m se_regimes show --kind transformations

"""

import argparse
from pathlib import Path

from se_regimes.app import run_report, run_show


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(
        prog="se_regimes",
        description="Evaluate Structural Explainability identity and persistence regimes.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # report
    report_parser = subparsers.add_parser(
        "report",
        help="Evaluate all cases and write the stress report.",
    )
    report_parser.add_argument(
        "--cases",
        type=Path,
        default=None,
        help="Cases directory (default: ./cases).",
    )
    report_parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Report output path (default: ./reports/stress_report.md).",
    )

    # show
    show_parser = subparsers.add_parser(
        "show",
        help="Show regime registry contents.",
    )
    show_parser.add_argument(
        "--kind",
        choices=["all", "regimes", "transformations"],
        default="all",
        help="Artifact subset to display.",
    )

    return parser


def main() -> int:
    """Run the command-line interface."""
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "report":
        return run_report(
            cases_dir=args.cases,
            report_path=args.report,
        )

    if args.command == "show":
        return run_show(kind=args.kind)

    parser.error(f"Unknown command: {args.command}")
    return 2
