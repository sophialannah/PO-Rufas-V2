import numpy as np

from entrega_final.sensibilidade import OUT, cases, changed_problem, make_model
from po_rufas_v2.etapa03 import load


def test_restriction_shift_preserves_other_rows_and_exact_numerator():
    instance = cases()[0][0]
    baseline = instance.prepare()
    change = ("restriction", "NDF_constraint_upper", 45., 40.5)
    changed = changed_problem(instance, change)
    model = make_model(changed, change)
    vector = np.asarray(baseline.data["x0"])
    index = model.names.index(change[1])
    delta = changed.original_residuals(vector) - baseline.original_residuals(vector)
    expected = np.zeros(len(delta))
    expected[index] = -4.5
    np.testing.assert_allclose(delta, expected)
    np.testing.assert_allclose(model.percentages[index] @ vector / sum(vector), changed.original_residuals(vector)[index])


def test_price_isolated_and_stock_contract_not_a_bound():
    instance = cases()[1][0]
    original = instance.prepare()
    old = original.config.price_list[0]
    modified = changed_problem(instance, ("price", 0, old, old * 1.2))
    assert modified.config.price_list[0] == old * 1.2
    assert original.config.price_list[1:] == modified.config.price_list[1:]
    np.testing.assert_array_equal(original.bounds, modified.bounds)
    assert len(load(OUT / "estoque.json")) == 84


def test_two_local_lp_dual_checks():
    for instance, _ in cases():
        data = load(OUT / f"{instance.identifier}-000.json")["methods"]["HiGHS-SLP"]["duals"]
        assert any(abs(m) > 1e-4 for m in data["row_marginals"])
        assert all(abs(row["observed"] - row["prediction"]) < 1e-10
                   for row in data["rhs_checks"] + data["bound_checks"] if row["observed"] is not None)
