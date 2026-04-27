"""Load, validate, and index the regime registry and transformation families.

This module loads regimes.toml and transformations.toml from the data directory.
"""

from dataclasses import dataclass, field
from importlib.resources import as_file, files
from pathlib import Path
import sys
import tomllib
from typing import Literal

REPO_ROOT = Path(__file__).parent.parent.parent
DATA_ROOT = files("se_regimes") / "data"
REGIMES_RESOURCE = DATA_ROOT / "regimes.toml"
TRANSFORMATIONS_RESOURCE = DATA_ROOT / "transformations.toml"

Outcome = Literal["PRS", "BRK", "INH", "TODO", "—"]


# === Typed default factories ===


def _regime_dict() -> dict[str, "Regime"]:
    return {}


def _family_dict() -> dict[str, "TransformationFamily"]:
    return {}


# === Data model ===


@dataclass
class Regime:
    """A structural explainability regime, defined by its behavior under transformations."""

    id: str
    label: str
    carrier: str | None
    split_theorem: str | None
    persistence_invariant: str
    break_condition: str
    transform_response: dict[str, Outcome]

    @property
    def is_split_product(self) -> bool:
        """True if this regime is a split product of another regime."""
        return self.split_theorem is not None

    @property
    def has_todo(self) -> bool:
        """True if this regime has any TODO placeholders in its definition."""
        return (
            self.persistence_invariant == "TODO"
            or self.break_condition == "TODO"
            or any(v == "TODO" for v in self.transform_response.values())
        )

    def predict(self, transformation: str) -> Outcome:
        """Return the predicted outcome for a given transformation family."""
        return self.transform_response.get(transformation, "TODO")


@dataclass
class TransformationFamily:
    """A family of transformations that can be applied to regimes."""

    id: str
    label: str
    description: str
    split_trigger_for: list[str]


@dataclass
class Registry:
    """Registry of regimes and transformation families, with validation and indexing."""

    regimes: dict[str, Regime] = field(default_factory=_regime_dict)
    families: dict[str, TransformationFamily] = field(default_factory=_family_dict)

    def regime(self, regime_id: str) -> Regime:
        """Return the Regime for the given id, or raise KeyError if not found."""
        if regime_id not in self.regimes:
            raise KeyError(f"Unknown regime: {regime_id!r}")
        return self.regimes[regime_id]

    def validate(self) -> list[str]:
        """Return a list of validation warnings.

        Empty list = registry is complete and consistent.
        """
        warnings: list[str] = []
        family_ids = set(self.families.keys())

        for r in self.regimes.values():
            if r.has_todo:
                warnings.append(
                    f"[{r.id}] contains TODO placeholders — regime incomplete"
                )
            missing = family_ids - set(r.transform_response.keys())
            if missing:
                warnings.append(
                    f"[{r.id}] missing transform_response for families: {sorted(missing)}"
                )
            extra = set(r.transform_response.keys()) - family_ids
            if extra:
                warnings.append(
                    f"[{r.id}] unknown transform families declared: {sorted(extra)}"
                )

        return warnings

    def coverage_matrix(self) -> dict[str, dict[str, Outcome]]:
        """Return regime_id -> family_id -> outcome."""
        return {
            rid: {fid: r.transform_response.get(fid, "—") for fid in self.families}
            for rid, r in self.regimes.items()
        }


# === Loader ===


def load(
    regimes_path: Path | None = None,
    transformations_path: Path | None = None,
) -> Registry:
    """Load the registry from TOML files, returning a Registry object."""
    if regimes_path is not None and transformations_path is not None:
        return _load_from_paths(regimes_path, transformations_path)

    with (
        as_file(REGIMES_RESOURCE) as packaged_regimes_path,
        as_file(TRANSFORMATIONS_RESOURCE) as packaged_transformations_path,
    ):
        return _load_from_paths(packaged_regimes_path, packaged_transformations_path)


def _load_from_paths(regimes_path: Path, transformations_path: Path) -> Registry:
    """Load the registry from concrete filesystem paths."""
    with regimes_path.open("rb") as f:
        raw_regimes = tomllib.load(f)

    with transformations_path.open("rb") as f:
        raw_families = tomllib.load(f)

    registry = Registry()

    for fam in raw_families.get("family", []):
        tf = TransformationFamily(
            id=fam["id"],
            label=fam["label"],
            description=fam.get("description", ""),
            split_trigger_for=fam.get("split_trigger_for", []),
        )
        registry.families[tf.id] = tf

    for reg in raw_regimes.get("regime", []):
        carrier = reg.get("carrier") or None
        split_theorem = reg.get("split_theorem") or None
        r = Regime(
            id=reg["id"],
            label=reg["label"],
            carrier=carrier,
            split_theorem=split_theorem,
            persistence_invariant=reg["persistence_invariant"],
            break_condition=reg["break_condition"],
            transform_response=dict(reg.get("transform_response", {})),
        )
        registry.regimes[r.id] = r

    return registry


if __name__ == "__main__":
    registry = load()
    print(
        f"Loaded {len(registry.regimes)} regimes, "
        f"{len(registry.families)} transformation families.\n"
    )
    warnings = registry.validate()
    if warnings:
        print("Validation warnings:")
        for w in warnings:
            print(f"  ! {w}")
    else:
        print("Registry valid; no warnings.")
    sys.exit(1 if warnings else 0)
