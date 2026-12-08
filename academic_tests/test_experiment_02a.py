import csv
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

from po_rufas_v2.experiment import (
    AUDIT, INSTANCES, Instance, as_fed_to_dry, calcium_box_certificate, confirm_reference, dry_to_as_fed,
    native_nutrition, solve, validate,
)
from RUFAS.biophysical.animal.nutrients.nutrition_supply_calculator import NutritionSupplyCalculator


@pytest.fixture(params=INSTANCES)
def instance(request):
    return Instance.load(request.param)


def test_replay_oficial(instance):
    confirm_reference(instance, solve(instance, "SLSQP"))


def test_adaptador_equivale_aos_callbacks(instance):
    problem = instance.prepare()
    alternative = problem.trust_constraint()
    lower, upper = problem.bounds.T
    delta = np.zeros_like(lower)
    delta[0] = 1
    for x in (np.array(problem.data["x0"]), (lower + upper) / 2, upper, upper + delta):
        np.testing.assert_array_equal(alternative.fun(x), problem.original_residuals(x))
        assert problem.objective(x) == pytest.approx(np.dot(x, problem.config.price_list), abs=1e-12)
    assert np.all(alternative.lb == 0)
    assert np.all(np.isinf(alternative.ub))
    assert len(alternative.lb) == len(problem.data["constraints"])


def test_preserva_razoes_e_validade_no_zero(instance):
    problem = instance.prepare()
    x = (problem.bounds[:, 0] + problem.bounds[:, 1]) / 2
    selected = next(rule for rule in problem.rules if rule["fun"].__name__ == "NDF_constraint_lower")
    original = selected["fun"]
    assert original(np.zeros_like(x), problem.config) == -1
    assert original(2 * x, problem.config) == pytest.approx(original(x, problem.config))
    report = validate(problem, np.zeros_like(x))
    assert not report["feasible"]
    assert report["nutrition_at_pen_means"]["approved"] is None


def test_validacao_separa_status_e_viabilidade(instance):
    problem = instance.prepare()
    captured = json.loads((AUDIT / f"replay-{instance.identifier}.json").read_text(encoding="utf-8"))
    vector = np.array(captured["result"]["x"])
    good = validate(problem, vector)
    assert good["feasible"] == (instance.identifier != "nrc")
    assert good["independent_cost"] == pytest.approx(captured["result"]["fun"], abs=1e-12)
    vector[0] = problem.bounds[0, 1] + 1
    assert not validate(problem, vector)["feasible"]


@pytest.mark.parametrize("invalid", [np.nan, np.inf, -np.inf])
def test_rejeita_nao_finitos(invalid):
    problem = Instance.load("nrc-automatico").prepare()
    vector = np.array(problem.data["x0"])
    vector[0] = invalid
    with pytest.raises(ValueError, match="finitos"):
        validate(problem, vector)


def test_conversao_de_unidades():
    x = as_fed_to_dry([15, 30], [20, 40])
    np.testing.assert_array_equal(x, [3, 12])
    np.testing.assert_array_equal(dry_to_as_fed(x, [20, 40]), [15, 30])
    with pytest.raises(ValueError):
        dry_to_as_fed(3, 0)


def test_estado_e_padroes_isolados():
    nrc = Instance.load("nrc-automatico")
    nasem = Instance.load("nasem").prepare()
    original_standard = getattr(NutritionSupplyCalculator, "nutrient_standard", None)
    first = nrc.prepare()
    original = native_nutrition(first, first.data["x0"])
    native_nutrition(nasem, nasem.data["x0"])
    first.config.price_list[0] = 101
    fresh = nrc.prepare()
    assert fresh.config.price_list[0] != 101
    assert original == native_nutrition(fresh, fresh.data["x0"])
    assert getattr(NutritionSupplyCalculator, "nutrient_standard", None) is original_standard


def test_trust_resolve_mesma_instancia_e_preserva_falha():
    successful = solve(Instance.load("nasem"), "trust-constr")
    assert successful["raw"]["feasible"]
    assert successful["result"]["success"]
    failed = solve(Instance.load("nrc"), "trust-constr")
    assert not failed["result"]["success"]
    assert not failed["raw"]["feasible"]
    assert failed["result"]["message"]


def test_calcio_certifica_inviabilidade_no_cenario_nrc_definido():
    certificate = calcium_box_certificate(Instance.load("nrc").prepare())
    assert certificate["certifies_infeasibility"]
    assert certificate["upper_corner_residual_g"] == pytest.approx(-18.7119638669282)
    assert not calcium_box_certificate(Instance.load("nrc-automatico").prepare())["certifies_infeasibility"]


def test_terminal_e_exportacao(tmp_path):
    command = [
        sys.executable, "-X", "utf8", "-m", "po_rufas_v2", "comparar",
        "--instancia", "nasem", "--repeticoes", "1", "--saida", str(tmp_path),
    ]
    run = subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8")
    assert "USD/animal/dia" in run.stdout and "trust-constr" in run.stdout
    data = json.loads((tmp_path / "resultados.json").read_text(encoding="utf-8"))
    assert len(data["scenarios"][0]["runs"]) == 2
    with (tmp_path / "resumo.csv").open(encoding="utf-8-sig", newline="") as stream:
        assert len(list(csv.DictReader(stream))) == 2
    for name in ("ingredientes", "restricoes", "nutrientes", "diferencas", "repeticoes"):
        assert (Path(tmp_path) / f"{name}.csv").is_file()
