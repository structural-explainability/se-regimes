"""Tests for se_regimes.registry"""

from se_regimes.registry import load


def test_load_returns_registry():
    registry = load()
    assert len(registry.regimes) == 9
    assert len(registry.families) == 3


def test_split_products_have_carriers():
    registry = load()
    for r in registry.regimes.values():
        if r.is_split_product:
            assert r.carrier is not None
            assert r.split_theorem is not None


def test_unsplit_regimes_have_no_split_theorem():
    registry = load()
    unsplit = [r for r in registry.regimes.values() if not r.is_split_product]
    assert len(unsplit) == 3
    for r in unsplit:
        assert r.split_theorem is None


def test_enr_split():
    registry = load()
    assert "ENR-L" in registry.regimes
    assert "ENR-I" in registry.regimes
    assert registry.regime("ENR-L").carrier == "ENR"
    assert registry.regime("ENR-I").carrier == "ENR"


def test_ctx_split():
    registry = load()
    assert "CTX-E" in registry.regimes
    assert "CTX-S" in registry.regimes


def test_nor_split():
    registry = load()
    assert "NOR-C" in registry.regimes
    assert "NOR-S" in registry.regimes


def test_enr_l_prs_under_bf():
    registry = load()
    assert registry.regime("ENR-L").predict("BF") == "PRS"


def test_enr_i_brk_under_bf():
    registry = load()
    assert registry.regime("ENR-I").predict("BF") == "BRK"


def test_ctx_e_prs_under_decomposition():
    registry = load()
    assert registry.regime("CTX-E").predict("decomposition") == "PRS"


def test_ctx_s_brk_under_decomposition():
    registry = load()
    assert registry.regime("CTX-S").predict("decomposition") == "BRK"


def test_nor_c_prs_under_nor_reorg():
    registry = load()
    assert registry.regime("NOR-C").predict("nor_reorg") == "PRS"


def test_nor_s_brk_under_nor_reorg():
    registry = load()
    assert registry.regime("NOR-S").predict("nor_reorg") == "BRK"
