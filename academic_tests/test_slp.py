import numpy as np
import pytest

from po_rufas_v2 import experiment
from po_rufas_v2.experiment import Instance
from po_rufas_v2.slp import Model, box_certificate, feasible, from_rufas, linearize, optimize, subproblem


def model(fun, *, x0=0.5, bounds=(0, 5), affine=None, branch=lambda _: None, equality=False):
    return Model(
        np.array([x0]), np.array([bounds], dtype=float), np.array([1.0]),
        lambda x: np.array([fun(x[0])]), ("g",), ("kg MS",), np.array([equality]), affine or {}, {}, branch,
    )


def test_linear_known_optimum_and_restoration():
    problem = model(lambda x: x - 2, affine={0: (np.array([1.0]), -2)})
    result = optimize(problem)
    assert result["classification"] == "convergente_viavel"
    assert result["x"] == pytest.approx([2])
    assert result["counters"]["restoration_iterations"] > 0
    assert result["trace"][0]["objective_candidate"] > result["trace"][0]["objective_current"]


def test_nonlinear_known_optimum_no_fallback(monkeypatch):
    monkeypatch.setattr(experiment, "minimize", lambda *a, **kw: pytest.fail("Nonlinear fallback"))
    problem = model(lambda x: x**2 - 4, x0=3)
    result = optimize(problem)
    assert result["x"] == pytest.approx([2], abs=2e-6)
    assert result["counters"]["highs_calls"] > 0
    assert result["counters"]["slsqp_calls"] == result["counters"]["trust_constr_calls"] == 0


def test_lower_cost_invalid_candidate_never_replaces_incumbent():
    problem = model(lambda x: 1 - (x - 3)**2, x0=3)
    result = optimize(problem)
    assert any(not row.get("candidate_feasible", True) for row in result["trace"])
    assert result["best_feasible"] is not None
    assert feasible(problem, result["x"], problem.residuals(result["x"]))
    assert result["x"][0] >= 2 - 1e-6


def test_affine_certificate():
    problem = model(lambda x: x - 6, affine={0: (np.array([1.0]), -6)})
    result = optimize(problem)
    assert result["termination"] == "inviabilidade_comprovada"
    assert result["certificate"]["upper"] == -1
    assert result["counters"]["highs_calls"] == 0


def test_scale_and_equalities():
    problem = model(lambda x: x / 1e3 - 1, x0=1500, bounds=(0, 2000), equality=True,
                    affine={0: (np.array([0.001]), -1)})
    result = optimize(problem)
    assert result["x"] == pytest.approx([1000])
    assert result["classification"] == "convergente_viavel"


def test_one_sided_when_probe_switches_branch():
    problem = model(lambda x: x - 1 if x < 2 else x + 10, x0=2,
                    branch=lambda x: x[0] >= 2, bounds=(0, 2.000001))
    x = problem.x0
    _, jac, _, _, missing, switched = linearize(problem, x, problem.residuals(x), problem.residuals, x)
    assert switched and not missing
    assert jac[0, 0] == pytest.approx(1, abs=1e-6)
    result = optimize(problem)
    assert any(row.get("crossed_branch") for row in result["trace"])
    assert feasible(problem, result["x"], problem.residuals(result["x"]))


def test_rounding_changes_feasibility_and_preserves_raw():
    problem = model(lambda q: 100 * (q - 1.0000004), x0=1.1,
                    affine={0: (np.array([100.0]), -100.00004)})
    result = optimize(problem)
    assert result["x"] == pytest.approx([1.0000004])
    assert any(row.get("candidate_feasible") and not row["rounded_feasible"] for row in result["trace"])


@pytest.mark.parametrize("name", ["nrc-automatico", "nrc", "nasem"])
def test_rufas_exact_rows_and_model_at_current_point(name):
    problem = Instance.load(name).prepare()
    slp = from_rufas(problem)
    x = slp.bounds.mean(axis=1)
    expected = slp.residuals(x)
    intercept, jac, scales, _, _, _ = linearize(slp, x, expected, slp.residuals, np.maximum(1, x))
    np.testing.assert_allclose(intercept / scales, expected, rtol=0, atol=1e-10)
    assert slp.prices @ x == pytest.approx(problem.objective(x), abs=1e-12)
    for i, row in slp.percentages.items():
        assert row @ x / sum(x) == pytest.approx(expected[i], abs=1e-10)
    _, lp = subproblem(slp, x, intercept, jac, scales, 0.1, np.maximum(1, x), True, [])
    assert all(max(abs(lower), abs(upper)) <= 0.1 for lower, upper in lp["bounds"][:len(x)])


def test_reference_calcium_certificate():
    problem = from_rufas(Instance.load("nrc").prepare())
    assert box_certificate(problem)["upper"] == pytest.approx(-18.7119638669282)


def test_percent_constraint_exact_in_positive_domain():
    def residuals(x):
        return np.array([sum(x) - 10, (40*x[0] + 10*x[1]) / sum(x) - 25])

    problem = Model(
        np.array([6., 4.]), np.array([[0., 10.], [0., 10.]]), np.array([2., 1.]),
        residuals, ("dry_matter", "fiber"), ("kg MS", "p.p."), np.array([True, False]),
        {0: (np.ones(2), -10)}, {1: np.array([15., -15.])}, dmi_floor=10,
    )
    result = optimize(problem)
    np.testing.assert_allclose(result["x"], [5, 5], rtol=0, atol=1e-9)
    assert result["classification"] == "convergente_viavel"


def test_budget_reports_no_convergence():
    problem = model(lambda x: x**2 - 4, x0=3)
    result = optimize(problem, max_iterations=1)
    assert result["termination"] == "limite_iteracoes"
    assert result["classification"] == "viavel_sem_convergencia"
    assert result["iterations"] == 1


def test_archive_trace_and_exclusive_cli(tmp_path):
    import csv
    import json
    from pathlib import Path
    import subprocess
    import sys

    folder = tmp_path / "slp"
    process = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "po_rufas_v2.etapa03", "resolver",
         "--repeticoes", "1", "--saida", str(folder), "--iteracoes"],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    assert "USD/animal/dia" in process.stdout and "restauracao" in process.stdout
    assert "SLSQP |" not in process.stdout and "trust-constr |" not in process.stdout
    case = json.loads((folder / "nrc-automatico.json").read_text(encoding="utf-8"))
    assert set(case["methods"]) == {"HiGHS-SLP"}
    slp = case["methods"]["HiGHS-SLP"]["slp"]
    assert slp["counters"]["slsqp_calls"] == slp["counters"]["trust_constr_calls"] == 0
    with (folder / "iteracoes.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == slp["iterations"]
    problem = Instance.load("nrc-automatico").prepare()
    for row in slp["trace"]:
        if "candidate" in row:
            vector = np.array(row["candidate"])
            np.testing.assert_allclose(row["candidate"], np.array(row["x"]) + row["direction"] + row["projection_delta"])
            np.testing.assert_allclose(problem.original_residuals(vector), row["residuals_candidate"])
            assert row["native_nutrition"] is not None
    assert Path(folder / "resumo.csv").exists()
