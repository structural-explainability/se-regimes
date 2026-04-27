# CLAUDE.md (se-regimes)

## Agent instructions

Follow repository-wide constraints defined in `AGENTS.md`.

## Purpose

Executable regime kernel for Structural Explainability identity and persistence regimes.
Defines the 9 regime profiles, transformation families, and invariant conditions.
Provides an engine for evaluating test cases against regime definitions.

This repo is authoritative for regime definitions.
It is not a pilot, mapping, or domain application.
Domain stress-test cases live in `se-regimes-pilot-{domain}` repos that depend on this one.

## Commands (uv-only; see AGENTS.md)

```shell
uv run python -m se_regimes.registry    # validate regimes.toml
uv run python -m se_regimes.engine --cases cases/ --report reports/stress_report.md
uv run pytest
```

## Key files

| File                         | Purpose                                                          |
| ---------------------------- | ---------------------------------------------------------------- |
| `regimes.toml`               | Single source of truth for all 9 regime profiles                 |
| `transformations.toml`       | Transformation family definitions (BF, decomposition, nor_reorg) |
| `src/se_regimes/registry.py` | Load, validate, index regimes                                    |
| `src/se_regimes/engine.py`   | Evaluate test cases; produce pass/fail + coverage matrix         |
| `src/se_regimes/report.py`   | Render stress_report.md                                          |
| `cases/`                     | Test case TOML files, organized by domain subdirectory           |
| `reports/`                   | Generated output (gitignored except .gitkeep)                    |

## Regime registry rules

- All 9 regime profiles must be present in `regimes.toml` before any pilot case suite runs.
- Each regime declares:
  - `id`, `label`, `carrier`, `split_theorem`, `persistence_invariant`,
  - `break_condition`, `transform_response`.
- `split_theorem = null` for the three unsplit regimes.
- `transform_response` keys must match the transformation families declared in `transformations.toml`.

## Test case rules

- Each case file is TOML, discovered by glob under `cases/`.
- Each `[[case]]` entry declares:
  - `id`, `domain`, `description`, `candidate_regime`, `transformations`, `expected`, `notes`.
- `expected` is a list of `{ after, regime, outcome }` where `outcome` is `PRS` or `BRK`.
- Case IDs must be unique across all files.

## Extensibility

- New regime: add entry to `regimes.toml`.
- New transformation family: add entry to `transformations.toml`, add key to each regime's `transform_response`.
- New domain suite: add `cases/{domain}/` directory with TOML files; engine discovers automatically.
- New invariant type: `persistence_invariant` is currently a string label;
  promote to callable when theory is precise enough.

## Dependency

Downstream pilot repos declare:

```toml
[tool.uv.sources]
se-regimes = { git = "https://github.com/structural-explainability/se-regimes" }
```
