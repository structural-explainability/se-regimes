"""Tests for se_regimes.engine"""

from pathlib import Path
import tempfile
import textwrap

import pytest

from se_regimes.engine import evaluate, load_cases
from se_regimes.registry import load as load_registry

REGISTRY = load_registry()


def make_case_file(content: str) -> Path:
    d = tempfile.mkdtemp()
    p = Path(d) / "cases.toml"
    p.write_text(textwrap.dedent(content))
    return Path(d)


def test_enr_l_prs_case_passes():
    cases_dir = make_case_file("""
        [[case]]
        id = "test-enr-l-001"
        domain = "test"
        description = "ENR-L persists under BF"
        candidate_regime = "ENR-L"
        transformations = ["BF"]
        notes = ""
        [[case.expected]]
        after = "BF"
        regime = "ENR-L"
        outcome = "PRS"
    """)
    cases = load_cases(cases_dir)
    assert len(cases) == 1
    result = evaluate(cases[0], REGISTRY)
    assert result.passed


def test_enr_i_brk_case_passes():
    cases_dir = make_case_file("""
        [[case]]
        id = "test-enr-i-001"
        domain = "test"
        description = "ENR-I breaks under BF"
        candidate_regime = "ENR-I"
        transformations = ["BF"]
        notes = ""
        [[case.expected]]
        after = "BF"
        regime = "ENR-I"
        outcome = "BRK"
    """)
    cases = load_cases(cases_dir)
    result = evaluate(cases[0], REGISTRY)
    assert result.passed


def test_wrong_outcome_fails():
    cases_dir = make_case_file("""
        [[case]]
        id = "test-enr-l-wrong"
        domain = "test"
        description = "ENR-L incorrectly declared as BRK under BF"
        candidate_regime = "ENR-L"
        transformations = ["BF"]
        notes = ""
        [[case.expected]]
        after = "BF"
        regime = "ENR-L"
        outcome = "BRK"
    """)
    cases = load_cases(cases_dir)
    result = evaluate(cases[0], REGISTRY)
    assert not result.passed
    assert any("PRS" in f for f in result.failures)


def test_unknown_regime_fails():
    cases_dir = make_case_file("""
        [[case]]
        id = "test-unknown"
        domain = "test"
        description = "Unknown regime"
        candidate_regime = "NONEXISTENT"
        transformations = []
        notes = ""
        expected = []
    """)
    cases = load_cases(cases_dir)
    result = evaluate(cases[0], REGISTRY)
    assert not result.passed


def test_duplicate_ids_raise():
    cases_dir = make_case_file("""
        [[case]]
        id = "dup-id"
        domain = "test"
        description = "First"
        candidate_regime = "ENR-L"
        transformations = []
        notes = ""
        expected = []

        [[case]]
        id = "dup-id"
        domain = "test"
        description = "Second"
        candidate_regime = "ENR-I"
        transformations = []
        notes = ""
        expected = []
    """)
    with pytest.raises(ValueError, match="Duplicate case id"):
        load_cases(cases_dir)
