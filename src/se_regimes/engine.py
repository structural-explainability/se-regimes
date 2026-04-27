"""engine.py - Evaluate test case suites against the regime registry.

Produces per-case pass/fail results and a coverage matrix.
"""

from dataclasses import dataclass, field
from pathlib import Path
import tomllib

from se_regimes.registry import Registry

# === Data model ===


@dataclass
class ExpectedStep:
    """Expected outcome after applying a transformation family to a regime."""

    after: str  # transformation family id
    regime: str  # expected regime id after transformation
    outcome: str  # PRS or BRK


@dataclass
class Case:
    """Concrete test case describing a transformation scenario and expected outcomes."""

    id: str
    domain: str
    description: str
    candidate_regime: str
    transformations: list[str]
    expected: list[ExpectedStep]
    notes: str
    source: str
    source_file: Path


def _str_list() -> list[str]:
    return []


@dataclass
class CaseResult:
    """Result of evaluating a test case."""

    case: Case
    passed: bool
    failures: list[str] = field(default_factory=_str_list)


# === Case loading ===


def load_cases(cases_dir: Path) -> list[Case]:
    """Load all cases from the given directory, ensuring unique case ids."""
    cases: list[Case] = []
    seen_ids: set[str] = set()

    for path in sorted(cases_dir.rglob("*.toml")):
        with path.open("rb") as f:
            raw = tomllib.load(f)
        for entry in raw.get("case", []):
            case_id = entry["id"]
            if case_id in seen_ids:
                raise ValueError(f"Duplicate case id: {case_id!r} in {path}")
            seen_ids.add(case_id)

            expected = [
                ExpectedStep(
                    after=e["after"],
                    regime=e["regime"],
                    outcome=e["outcome"],
                )
                for e in entry.get("expected", [])
            ]
            cases.append(
                Case(
                    id=case_id,
                    domain=entry["domain"],
                    description=entry["description"],
                    candidate_regime=entry["candidate_regime"],
                    transformations=entry.get("transformations", []),
                    expected=expected,
                    notes=entry.get("notes", ""),
                    source=entry.get("source", ""),
                    source_file=path,
                )
            )

    return cases


# === Evaluation ===


def evaluate(case: Case, registry: Registry) -> CaseResult:
    """Evaluate a single case against the registry, returning a CaseResult."""
    failures: list[str] = []

    if case.candidate_regime not in registry.regimes:
        return CaseResult(
            case=case,
            passed=False,
            failures=[f"Unknown candidate_regime: {case.candidate_regime!r}"],
        )

    regime = registry.regime(case.candidate_regime)

    for step in case.expected:
        if step.after not in registry.families:
            failures.append(f"Unknown transformation family: {step.after!r}")
            continue

        predicted = regime.predict(step.after)

        if predicted == "TODO":
            failures.append(
                f"transform_response for [{regime.id}].{step.after} is TODO — "
                f"cannot evaluate; expected {step.outcome}"
            )
        elif predicted == "INH":
            # INH means "inherited from carrier — no split pressure here"
            # Informational, not a failure.
            pass
        elif predicted != step.outcome:
            failures.append(
                f"[{step.after}] predicted {predicted}, expected {step.outcome}"
            )

    return CaseResult(case=case, passed=len(failures) == 0, failures=failures)


def run(cases_dir: Path, registry: Registry) -> list[CaseResult]:
    """Run all cases in the given directory against the registry."""
    cases = load_cases(cases_dir)
    return [evaluate(c, registry) for c in cases]


# === Coverage matrix ===


def build_coverage(
    results: list[CaseResult],
    registry: Registry,
) -> dict[str, dict[str, list[str]]]:
    """Return regime_id -> family_id -> list of case ids exercising that cell.

    Empty list means no coverage for that regime x family combination.
    """
    matrix: dict[str, dict[str, list[str]]] = {
        rid: {fid: [] for fid in registry.families} for rid in registry.regimes
    }
    for result in results:
        rid = result.case.candidate_regime
        if rid not in matrix:
            continue
        for step in result.case.expected:
            if step.after in matrix[rid]:
                matrix[rid][step.after].append(result.case.id)
    return matrix
