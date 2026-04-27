# Changelog

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

## [Unreleased]

---

## [0.1.1] - 2026-04-27

### Changed

- Canonical regime artifacts:
  - `data/regimes.toml`
  - `data/transformations.toml`
- Moved to:
  - `src/se_regimes/data/regimes.toml`
  - `src/se_regimes/data/transformations.toml`
- Changed `pyproject.toml`, `README.md`, and more to reflect the change.

---

## [0.1.0] - 2026-04-27

### Added

- Initial release of `se-regimes`
- Canonical regime artifacts:
  - `data/regimes.toml`
  - `data/transformations.toml`
- Nine regime profiles:
  - `OBL`
  - `OCC`
  - `REC`
  - `ENR-L`
  - `ENR-I`
  - `CTX-E`
  - `CTX-S`
  - `NOR-C`
  - `NOR-S`
- Three transformation families:
  - `BF`
  - `decomposition`
  - `nor_reorg`
- Identity response vocabulary:
  - `PRS`
  - `BRK`
  - `INH`
- Stress report generation with:
  - rule matrix
  - case coverage matrix
  - case result table
- SE_MANIFEST repository declaration for `se-regimes`
- Minimal Python CLI for inspecting artifacts
- Documentation site with folder-based navigation
- CI: GitHub Actions for lint, type check, tests, and docs build
- Repository hygiene:
  - Ruff lint and format
  - pre-commit hooks

---

## Notes on versioning and releases

- We use **SemVer**:
  - **MAJOR** – breaking changes to artifact structure or validation semantics
  - **MINOR** – backward-compatible additions to schema or validation rules
  - **PATCH** – fixes, documentation, tooling
- Versions are driven by git tags. Tag `vX.Y.Z` to release.
- Docs are deployed per version tag and aliased to **latest**.
- Sample commands:

```shell
# as needed
git tag -d v0.1.0
git push origin :refs/tags/v0.1.0

# new tag / release
git tag v0.1.0 -m "0.1.0"
git push origin v0.1.0
```

[Unreleased]: https://github.com/structural-explainability/se-regimes/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/structural-explainability/se-regimes/releases/tag/v0.1.0
