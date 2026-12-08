import copy
import json

import numpy as np
import pytest

from po_rufas_v2.etapa04 import BASE, corpus, synthetic, verify_transaction
from po_rufas_v2.operational import daily_replay, herd_request, nutrition_reasons, policies, repair


def test_units_and_aggregation():
    dry_kg = 5 * 30 / 100
    assert dry_kg / (30 / 100) == 5
    assert dry_kg / 1000 == 0.0015
    assert herd_request({"a": {"animals": 3, "ration": {"1": dry_kg}},
                         "b": {"animals": 2, "ration": {"1": 0.25}}}) == {1: 5.0}


@pytest.mark.parametrize(("name", "accepted", "purchase"), [
    ("suficiente", True, 0), ("limite", True, 4), ("insuficiente", False, 0),
    ("zero_compravel", True, 2), ("zero_nao_compravel", False, 0),
    ("id_indisponivel", False, 0), ("residuo_deducao", True, 0),
])
def test_stock_scenarios(name, accepted, purchase):
    result = synthetic()[name]
    assert result["feasible"] == accepted
    assert result["purchase_usd"] == purchase
    assert all(value == pytest.approx(0) for source in result["mass_balance_residual"].values()
               for value in source.values())


def test_native_transactions_without_mutation():
    capture = json.loads((BASE / "freestall-validado/captura/estado.json").read_text(encoding="utf-8"))
    snapshot = copy.deepcopy(capture)
    assert len(capture["transactions"]) == 4
    for state in capture["transactions"]:
        original = verify_transaction(state)
        assert original == daily_replay(state, original["demand"])
        assert original["purchase_usd"] == 0
    assert capture == snapshot


def test_discrete_repair_preserves_original_constraints():
    problem = corpus()[0]["nrc-automatico"].prepare()
    x = np.array([0.2552795058626534, 7.40788e-13, 6.566493652883376, 6.974e-13, 26.81528582085755])
    assert repair(problem, x, budget=0)["status"] == "not_found_in_budget"
    result = repair(problem, x)
    assert not result["before"]["feasible"]
    assert result["after"]["feasible"]
    assert sum(map(abs, result["ticks"])) == 1


def test_policy_does_not_equate_convergence_with_acceptance():
    assert [row["accept_candidate"] for row in policies(False, True, True, False).values()] == [False, True, False]
    assert [row["accept_candidate"] for row in policies(True, False, True, True).values()] == [True, False, False]
    assert [row["accept_candidate"] for row in policies(True, True, False, True).values()] == [True, True, False]
    assert [row["accept_candidate"] for row in policies(True, True, True, True).values()] == [True, True, True]


def test_negative_opinion_counts_original_criteria():
    values = dict.fromkeys(("metabolizable_protein", "ndf_percent", "fat_percent", "dry_matter",
                           "maintenance_energy", "growth_energy", "calcium", "phosphorus",
                           "forage_ndf_percent"), 0)
    values["fat_percent"] = -0.1
    assert nutrition_reasons({"approved": False, "evaluation": values}, "GROWING") == ["fat_percent"]
