from pathlib import Path

import pytest

from docs.reconstrucao_v2.etapa05b.dinamica import BASE, compare_reports, math_signature
from docs.reconstrucao_v2.etapa05b.nutricao import diagnose
from po_rufas_v2.etapa03 import load


FINAL = BASE / "resultados"


def test_dedup_separates_problem_from_algorithm_initialization():
    problem = {"x0": [1], "bounds": [[0, 2]], "standard": "NASEM"}
    assert math_signature(problem) == math_signature(problem | {"x0": [2]})
    assert math_signature(problem) != math_signature(problem | {"standard": "NRC"})


def test_full_farm_stock_and_reformulations():
    folder = FINAL / "7d"
    assert compare_reports(folder)["values_equal"]
    stock = load(folder / "estoque.json")
    assert len(stock["transactions"]) == 7 and stock["native_stock_columns"] > 0
    assert any(row["purchase_usd"] > 0 for row in stock["ledger"].values())
    assert all(abs(row["residual_kg_ms"]) < 1e-8 for row in stock["ledger"].values())
    summary = load(folder / "resumo.json")
    assert len(summary["formulation_dates"]) >= 2
    assert summary["distinct"] > load(FINAL / "1d/resumo.json")["distinct"]
    assert not any(row.get("highs_strict") for row in summary["rows"])


def test_nasem_structural_zeros_and_official_fat_decision():
    folder = FINAL / "1d"
    identifier = "grupo-002-tentativa-01"
    job = load(folder / f"{identifier}-entrada.json")
    result = load(folder / f"{identifier}-resultado.json")
    diagnostic = diagnose(job, result)["diagnostics"]["highs_hipotetica"]
    assert diagnostic["structural_zeros"] == ["maintenance_energy", "growth_energy"]
    energy = diagnostic["criteria"]["maintenance_energy"]
    assert energy["residual"] == pytest.approx(-energy["required"])
    assert diagnostic["fat_below_ceiling_but_rejected"]
    assert diagnostic["official"] is False and diagnostic["stock_feasible"]
    assert result["applied_native"]["ration"] == job["group"]["applied_ration"]
    assert result["highs"]["repair"]["status"] == "repaired"
    counts = result["highs"]["slp"]["counters"]
    assert counts["slsqp_calls"] == counts["trust_constr_calls"] == 0


def test_nrc_offers_in_replay_are_not_structural_zeros():
    path = Path("docs/reconstrucao_v2/etapa05a/evidencias/1d/grupo-000-tentativa-00-resultado.json")
    result = load(path)
    assert result["standard"] == "NRC"
    native = result["applied_native"]["criteria"]
    assert native["maintenance_energy"]["observed"] > 0
    assert native["growth_energy"]["observed"] > 0
