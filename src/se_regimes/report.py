"""report.py - Generate stress_report.md from engine results."""

from pathlib import Path

from se_regimes.engine import CaseResult
from se_regimes.registry import Registry


def write_report(
    path: Path,
    results: list[CaseResult],
    coverage: dict[str, dict[str, list[str]]],
    registry: Registry,
    reg_warnings: list[str],
) -> None:
    """Write the stress report to the given path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []

    passed = sum(1 for r in results if r.passed)
    failed = sum(1 for r in results if not r.passed)
    family_ids = list(registry.families.keys())

    lines += [
        "# se-regimes stress report",
        "",
        f"**Regimes:** {len(registry.regimes)}  "
        f"**Families:** {len(registry.families)}  "
        f"**Cases:** {len(results)}  "
        f"**Passed:** {passed}  "
        f"**Failed:** {failed}",
        "",
    ]

    if reg_warnings:
        lines += ["## Registry warnings", ""]
        for warning in reg_warnings:
            lines.append(f"- {warning}")
        lines.append("")

    header = "| regime |" + "".join(f" {fid} |" for fid in family_ids)
    sep = "| --- |" + "".join(" --- |" for _ in family_ids)

    # --- Rule matrix (from registry, always populated) ---
    lines.append("## Rule matrix")
    lines.append("")
    lines.append(
        """_Declared responses from `src/se_regimes/data/regimes.toml` (theory-level assertions, not empirically validated)._
_Populated from registry regardless of case coverage._"""
    )
    lines.append("")

    lines += [header, sep]
    for regime_id, regime in registry.regimes.items():
        row = f"| `{regime_id}` |"
        for family_id in family_ids:
            value = regime.transform_response.get(family_id, "-")
            row += f" {value} |"
        lines.append(row)
    lines.append("")

    lines.append(
        """Legend for rule matrix:
- PRS = Preserves identity. The transformation does not change identity under the regime.
- BRK = Breaks identity. The transformation produces a distinct identity under the regime.
- INH = Inherits identity.
  The transformation does not operate on the identity criteria tracked by the regime;
  identity is carried forward without a PRS/BRK determination at this layer."""
    )
    lines.append("")

    # --- Case coverage matrix ---
    lines.append("## Case coverage matrix")
    lines.append("")
    lines.append("_Which regime x family pairs have at least one stress-test case._")
    lines.append("")

    lines += [header, sep]
    for regime_id in registry.regimes:
        row = f"| `{regime_id}` |"
        for family_id in family_ids:
            cell = coverage[regime_id][family_id]
            row += f" {'x' if cell else '-'} |"
        lines.append(row)
    lines.append("")

    # --- Failures ---
    if failed:
        lines += ["## Failures", ""]
        for result in results:
            if not result.passed:
                lines.append(f"### {result.case.id}")
                lines.append(f"- domain: `{result.case.domain}`")
                lines.append(f"- candidate_regime: `{result.case.candidate_regime}`")
                lines.append(f"- description: {result.case.description}")
                for message in result.failures:
                    lines.append(f"- **{message}**")
                lines.append("")

    # --- All cases ---
    lines += ["## All cases", ""]
    lines.append("| id | domain | regime | expected | result |")
    lines.append("| --- | --- | --- | --- | --- |")
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        expected = ", ".join(
            f"{step.after}:{step.outcome}" for step in result.case.expected
        )
        lines.append(
            f"| `{result.case.id}` | `{result.case.domain}` "
            f"| `{result.case.candidate_regime}` | `{expected}` | {status} |"
        )

    if not results:
        lines.append("| - | - | - | - | - |")

    path.write_text("\n".join(lines) + "\n")
