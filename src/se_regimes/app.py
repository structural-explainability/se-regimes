"""app.py - Application orchestration for se_regimes."""

from pathlib import Path

from se_regimes.engine import build_coverage
from se_regimes.engine import run as run_cases
from se_regimes.registry import load as load_registry
from se_regimes.report import write_report


def run_report(
    *, cases_dir: Path | None = None, report_path: Path | None = None
) -> int:
    """Evaluate all cases and write the stress report."""
    repo_root = Path.cwd()
    cases_dir = cases_dir or repo_root / "cases"
    report_path = report_path or repo_root / "reports" / "stress_report.md"

    registry = load_registry()
    reg_warnings = registry.validate()

    if reg_warnings:
        print("Registry warnings:")
        for w in reg_warnings:
            print(f"  ! {w}")

    if not cases_dir.exists():
        print(f"Cases directory not found: {cases_dir}")
        print("Registry loaded. No cases to evaluate.")
        return 0

    results = run_cases(cases_dir, registry)
    coverage = build_coverage(results, registry)

    passed = sum(1 for r in results if r.passed)
    failed = sum(1 for r in results if not r.passed)

    print(f"Results: {passed} passed, {failed} failed ({len(results)} total)")

    if failed:
        for r in results:
            if not r.passed:
                print(f"  FAIL {r.case.id}")
                for msg in r.failures:
                    print(f"       {msg}")

    write_report(report_path, results, coverage, registry, reg_warnings)
    print(f"Report written to {report_path}")

    return 1 if (failed or reg_warnings) else 0


def run_show(*, kind: str = "all") -> int:
    """Show regime registry contents."""
    repo_root = Path.cwd()
    data_dir = repo_root / "data"

    items: list[str] = []

    if kind in ("all", "regimes"):
        items.append(str(data_dir / "regimes.toml"))

    if kind in ("all", "transformations"):
        items.append(str(data_dir / "transformations.toml"))

    print("se-regimes data artifacts:")
    for item in items:
        print(f"  - {item}")

    if kind in ("all", "regimes"):
        registry = load_registry()
        print(f"\nRegimes loaded: {len(registry.regimes)}")
        for r in registry.regimes.values():
            split_tag = f"  [{r.split_theorem}]" if r.split_theorem else "  [unsplit]"
            print(f"  {r.id:<12}{split_tag}")

    return 0
