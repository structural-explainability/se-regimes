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
        for w in reg_warnings:
            lines.append(f"- {w}")
        lines.append("")

    # --- Rule matrix (from registry, always populated) ---
    lines += [
        "## Rule matrix",
        "",
        "_Declared responses from the regime registry (se-regimes): theory-level assertions, not empirically validated._\n"
        "_Populated from registry regardless of case coverage._",
        "",
    ]
    header = "| regime |" + "".join(f" {fid} |" for fid in family_ids)
    sep = "| --- |" + "".join(" --- |" for _ in family_ids)
    lines += [header, sep]
    for rid, regime in registry.regimes.items():
        row = f"| `{rid}` |"
        for fid in family_ids:
            val = regime.transform_response.get(fid, "-")
            row += f" {val} |"
        lines.append(row)
    lines.append("")

    lines += [
        "Legend for rule matrix:",
        "",
        "- PRS = Preserves identity. The transformation does not change identity under the regime.",
        "- BRK = Breaks identity. The transformation produces a distinct identity under the regime.",
        "- INH = Inherits identity.",
        "  The transformation does not operate on the identity criteria tracked by the regime;",
        "  identity is carried forward without a PRS/BRK determination at this layer.",
        "",
    ]

    # --- Case coverage matrix (✓ / - per cell) ---
    lines += [
        "## Case coverage matrix",
        "",
        "_Which regime x family pairs have at least one stress-test case._",
        "",
    ]
    lines += [header, sep]
    for rid in registry.regimes:
        row = f"| `{rid}` |"
        for fid in family_ids:
            cell = coverage[rid][fid]
            row += f" {'✓' if cell else '-'} |"
        lines.append(row)
    lines.append("")

    # --- Failures ---
    if failed:
        lines += ["## Failures", ""]
        for r in results:
            if not r.passed:
                lines.append(f"### {r.case.id}")
                lines.append(f"- domain: `{r.case.domain}`")
                lines.append(f"- candidate_regime: `{r.case.candidate_regime}`")
                lines.append(f"- description: {r.case.description}")
                for msg in r.failures:
                    lines.append(f"- **{msg}**")
                lines.append("")

    # --- All cases ---
    lines += ["## All cases", ""]
    lines.append("| id | domain | regime | expected | source | result |")
    lines.append("| -- | --- | --- | --- | --- | --- |")
    for r in results:
        status = "✓" if r.passed else "✗"
        expected_str = ", ".join(f"`{s.after}:{s.outcome}`" for s in r.case.expected)
        source_str = f"`{r.case.source}`" if r.case.source else "-"
        lines.append(
            f"| `{r.case.id}` | `{r.case.domain}` "
            f"| `{r.case.candidate_regime}` | {expected_str} | {source_str} | {status} |"
        )
    if not results:
        lines.append("| - | - | - | - | - | - |")

    path.write_text("\n".join(lines) + "\n")
