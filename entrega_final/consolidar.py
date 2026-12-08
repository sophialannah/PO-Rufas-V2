"""Check frozen evidence and export compact evidence and scientific plots."""

import hashlib
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from po_rufas_v2.etapa03 import load
from po_rufas_v2.etapa04 import atomic
from po_rufas_v2.experiment import Instance
from po_rufas_v2.slp import from_rufas, subproblem


ROOT = Path("entrega_final")
EVIDENCE = ROOT / "evidencias"
DOCS = Path("docs/reconstrucao_v2")


def main():
    final = DOCS / "etapa05b/resultados"
    checks = {}
    for day in (1, 7):
        folder = final / f"{day}d"
        eq = load(folder / "equivalencia.json")
        paths = [folder / mode / "saida.csv" for mode in ("controle", "captura")]
        assert paths[0].read_bytes() == paths[1].read_bytes()
        assert all(hashlib.sha256(path.read_bytes()).hexdigest() == eq["sha256"][mode]
                   for path, mode in zip(paths, ("controle", "captura")))
        checks[str(day)] = eq
    stock = load(final / "7d/estoque.json")["ledger"]
    rows = load(final / "7d/resumo.json")["rows"]
    eligible, = [r for r in rows if r["stock_delta_usd_animal_day"] is not None]
    summary = {"equivalence": checks, "distinct": len({r["signature"] for r in rows}),
               "purchases_usd": sum(r["purchase_usd"] for r in stock.values()),
               "purchases_kg_ms": sum(r["movements_kg_ms"]["purchase_feed"] for r in stock.values()),
               "fed_kg_ms": sum(r["fed_kg_ms"] for r in stock.values()),
               "balance_max_kg_ms": max(abs(r["residual_kg_ms"]) for r in stock.values()),
               "stock_feasible": sum(r["highs_stock"] for r in rows),
               "highs_rounded_feasible": sum(r["highs_processed_viable"] for r in rows),
               "highs_repaired": sum(r["highs_repaired"] for r in rows),
               "highs_official_approved": sum(r["highs_official"] for r in rows), "paired": eligible}
    atomic(EVIDENCE / "verificacao-05b.json", summary)
    case = load(DOCS / "etapa03/experimento/nrc-automatico.json")
    slp = case["methods"]["HiGHS-SLP"]["slp"]
    step = slp["trace"][0]
    model = from_rufas(Instance.load("nrc-automatico").prepare())
    array = lambda name: np.asarray(step[name])
    x = array("x")
    divisors = np.array([sum(x) if i in model.percentages else 1 for i in range(len(model.names))])
    objective, lp = subproblem(model, x, array("model_intercept"), array("jacobian"), divisors,
                               step["radius"], array("scale_x"), True, step["blocked_columns"])
    lp_solution = np.r_[array("direction") / array("scale_x"), array("artificial_slacks")]
    assert np.max(lp["A_ub"] @ lp_solution - lp["b_ub"]) < 1e-8
    atomic(EVIDENCE / "iteracao-real.json", {"instance": case["instance"], "units": model.units,
           "names": model.names, "ingredient_ids": [23, 44, 50, 104, 110], "objective": objective,
           "lp_solution": lp_solution, "lp_value": objective @ lp_solution, "matrix": lp, "trace": step})
    projection = pd.Series({"SLSQP": eligible["slsqp_processed_usd_animal_day"],
                            "HiGHS reparado": eligible["highs_repaired_usd_animal_day"]})
    fig, ax = plt.subplots(figsize=(7, 2.2), layout="constrained")
    bars = ax.barh(projection.index, projection.values, color=["#215b4f", "#b66a28"])
    ax.bar_label(bars, fmt="%.4f", padding=5)
    ax.set(xlabel="USD/animal/dia", xlim=(0, 4.25), title="Lactação · único par comparável com estoque")
    fig.savefig(EVIDENCE / "custo-observacional.png", dpi=170)
    plt.close(fig)

    destination = EVIDENCE / "sensibilidade"
    if not (destination / "comparacao.csv").exists():
        return
    frame = pd.read_csv(destination / "comparacao.csv")
    by_method = frame.groupby(["instance", "method"]).agg(
        scenarios=("scenario", "size"), raw=("raw_feasible", "sum"), rounded=("rounded_feasible", "sum"),
        convergence=("converged", "sum"), med_seconds=("seconds", "median")).reset_index()
    computed = frame[frame.delta_usd_animal_day.notna() & (frame.kind != "baseline")]
    impact = computed.groupby(["instance", "method", "kind", "parameter"]).delta_usd_animal_day.agg(
        min_delta="min", max_delta="max", pairs="count").reset_index()
    inventory = pd.read_csv(destination / "estoque.csv")
    atomic(destination / "resumo.json", {"scenarios": int(frame.scenario.nunique()),
           "solver_evaluations": len(frame), "stock_evaluations": len(inventory),
           "stock_status": Counter(str(value) for value in inventory.stock_feasible),
           "stock_with_purchase": int((inventory.purchase_usd > 0).sum()),
           "by_method": by_method.to_dict(orient="records"), "impact": impact.to_dict(orient="records")})
    for instance, items in impact.groupby("instance"):
        for method, values in items.groupby("method"):
            top = values.assign(impact=values[["min_delta", "max_delta"]].abs().max(axis=1)).nlargest(9, "impact")
            label = top.kind + " · " + top.parameter
            fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
            low = top.min_delta.clip(upper=0)
            high = top.max_delta.clip(lower=0)
            ax.barh(label, low, color="#34756b")
            ax.barh(label, high, color="#b66a28")
            ax.scatter(top.min_delta, label, color="#234039", s=14, zorder=4)
            ax.scatter(top.max_delta, label, color="#71411d", s=14, zorder=4)
            ax.invert_yaxis()
            ax.axvline(0, color="#283832", linewidth=.8)
            ax.set(title=f"{instance} · {method}", xlabel="Diferença de custo bruto viável (USD/animal/dia)")
            fig.savefig(destination / f"tornado-{instance}-{method}.png", dpi=150)
            plt.close(fig)


if __name__ == "__main__":
    main()
