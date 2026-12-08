"""Summarize staged evidence without treating missing stock as failure."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from po_rufas_v2.etapa03 import load
from po_rufas_v2.etapa04 import atomic
from po_rufas_v2.etapa04b import FOLDER


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=FOLDER / "evidencias")
    out = parser.parse_args().saida
    results = defaultdict(list)
    cases = [load(path) for path in sorted(out.glob("caso-*.json"))]
    for case in cases:
        for row in case["rows"]:
            results[case["split"], row["method"]].append(row)
    summary = []
    for (split, method), rows in results.items():
        feasible = [r for r in rows if r["processed"]["feasible"]]
        summary.append({
            "split": split, "method": method, "instances": len(rows),
            "raw_viable": sum(r["raw"]["feasible"] for r in rows),
            "processed_viable": len(feasible),
            "repaired": sum((r["repair"] or {}).get("status") == "repaired" for r in rows),
            "converged": sum(r["converged"] for r in rows),
            "processed_viable_without_convergence": sum(not r["converged"] for r in feasible),
            "official_positive": sum(r["official_nutrition"] is True for r in rows),
            "official_unavailable": sum(r["official_nutrition"] is None for r in rows),
            "evaluator_disagreements": sum(r["official_nutrition"] is False for r in feasible),
            "stock_sufficient": sum(r["stock"] is not None and r["stock"]["feasible"] for r in rows),
            "stock_insufficient": sum(r["stock"] is not None and not r["stock"]["feasible"] for r in rows),
            "stock_unavailable": sum(r["stock"] is None for r in rows),
            "strict_pass": sum(r["policy"]["C"]["accept_candidate"] for r in rows),
            "solver_seconds_median": median(r["solver_seconds"] for r in rows),
            "repair_seconds_when_successful": [r["repair"]["seconds"] for r in rows
                                               if (r["repair"] or {}).get("status") == "repaired"],
            "failure_status_counts": Counter(str(r["solver_status"]) for r in rows if not r["converged"]),
            "processed_outcome_counts": Counter(r["reason"] for r in rows),
        })
    cost = []
    for case in cases:
        valid = [row for row in case["rows"] if row["processed"]["feasible"]]
        if len(valid) >= 2:
            cost.append({"instance": case["instance"], "split": case["split"],
                         "mathematical_usd_animal_day": {r["method"]: r["processed"]["independent_cost"] for r in valid},
                         "strict_usd_animal_day": {r["method"]: r["processed"]["independent_cost"] for r in valid
                                                  if r["policy"]["C"]["accept_candidate"]}})
    atomic(out / "resumo.json", {"cases": len(cases), "summary": summary, "comparable_costs": cost})
    print(f"{len(cases)} instâncias, {sum(len(r) for r in results.values())} avaliações")


if __name__ == "__main__":
    main()
