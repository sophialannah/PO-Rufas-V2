import json

import numpy as np

from po_rufas_v2.etapa04 import BASE
from po_rufas_v2.etapa04b import adaptive_repair, nutrient_rows, observer_candidate
from po_rufas_v2.experiment import Instance
from po_rufas_v2.operational import policies
from po_rufas_v2.slp import from_rufas


def lactation():
    path = BASE / "evidencias/freestall-dia0-curral3-2.json"
    case = json.loads(path.read_text(encoding="utf-8"))
    problem = Instance("lactacao", json.dumps(case["model"]).encode()).prepare()
    return problem, case["case"]["methods"]["HiGHS-SLP"]


def test_real_repair_retains_box_and_all_nonlinear_constraints():
    problem, result = lactation()
    assert result["raw"]["feasible"] and not result["rounded"]["feasible"]
    vector = result["result"]["x"]
    assert adaptive_repair(problem, vector, radius=0)["status"] == "radius_limit"
    assert adaptive_repair(problem, vector, seconds=0)["status"] == "budget_limit"
    assert adaptive_repair(problem, vector, evaluations=0)["status"] == "budget_limit"
    repaired = adaptive_repair(problem, vector, seconds=10)
    assert repaired["status"] == "repaired"
    quantities = np.array([row["kg_ms"] for row in repaired["after"]["ingredients"]])
    np.testing.assert_allclose(quantities * 1_000_000, np.rint(quantities * 1_000_000))
    assert repaired["after"]["feasible"]
    model = from_rufas(problem)
    assert model.branch(vector) == model.branch(quantities)
    assert np.all(quantities >= model.bounds[:, 0])
    assert np.all(quantities <= model.bounds[:, 1])


def test_official_fat_margin_and_unavailable_opinion():
    problem, result = lactation()
    opinion = result["native_nutrition"]
    rows = nutrient_rows(problem, opinion)
    assert rows["fat_percent"]["observed"] < rows["fat_percent"]["required"]
    assert rows["fat_percent"]["residual"] > 0 and not rows["fat_percent"]["official_pass"]
    assert not rows["maintenance_energy"]["official_pass"]
    assert not opinion["approved"] and nutrient_rows(problem, None) is None
    assert not policies(False, True, True, None)["C"]["accept_candidate"]
    assert not policies(True, False, True, True)["C"]["accept_candidate"]


def test_observer_payload_is_detached_from_live_input_and_candidate():
    simulator = {"diet": [3], "stock": {"1": 44}, "purchases": [], "animals": [3]}
    result = {"x": [5]}
    observation = observer_candidate(json.dumps(simulator).encode(), result)
    observation["candidate"]["x"][0] = 9
    observation["snapshot"]["stock"]["1"] = 0
    assert simulator == {"diet": [3], "stock": {"1": 44}, "purchases": [], "animals": [3]}
    assert result == {"x": [5]}
