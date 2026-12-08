"""Consolidate observer evidence and trace prior nutrition findings."""

from collections import Counter
from statistics import median

from po_rufas_v2.etapa03 import load
from po_rufas_v2.etapa04 import atomic
from po_rufas_v2.etapa05a import BASE


def main():
    evidence = BASE / "evidencias"
    summaries = []
    for days in (1, 3, 7):
        folder = evidence / f"{days}d"
        if not (folder / "resumo.json").exists():
            continue
        source = load(folder / "resumo.json")
        reports = [load(path) for path in sorted(folder.glob("grupo-*-resultado.json"))]
        valid = [r for r in reports if "error" not in r]
        rows = [r for r in source["rows"] if "error" not in r]
        summaries.append({
            "days": days, "equivalence": load(folder / "equivalencia.json"),
            "groups": source["groups"], "attempts": len(reports),
            "distinct": len({r["snapshot_sha256"] for r in valid}),
            "worker_errors": [r["error"] for r in reports if "error" in r],
            "terminations": Counter(r["highs_termination"] for r in rows),
            "highs_raw_viable": sum(r["highs_raw_viable"] for r in rows),
            "highs_processed_viable": sum(r["highs_processed_viable"] for r in rows),
            "highs_repaired": sum(r["highs_repaired"] for r in rows),
            "highs_approved": sum(r["highs_approval"] is True for r in rows),
            "highs_nutrition_missing": sum(r["highs_approval"] is None for r in rows),
            "stock_missing": sum(r["highs_stock"] is None for r in rows),
            "median_slsqp_seconds": median(r["native_seconds"] for r in rows) if rows else None,
            "median_highs_seconds": median(r["highs_seconds"] for r in rows) if rows else None,
            "comparisons": {key: [r["comparable"][key] for r in rows if r["comparable"][key] is not None]
                            for key in ("raw", "processed", "stock", "strict")},
        })
    historical = []
    prior = BASE.parent / "etapa04b"
    contexts = {(r["instance"], r["method"]): r for r in load(prior / "diagnostico-contexto.json")}
    for path in sorted((prior / "evidencias").glob("caso-freestall-*.json")):
        case = load(path)
        for row in case["rows"][:3]:
            criteria = row["nutrition"]
            context = contexts[case["instance"], row["method"]]
            historical.append({"instance": case["instance"], "category": case["category"],
                               "standard": case["standard"], "method": row["method"],
                               "solver_energy_rows": [r for r in row["processed"]["residuals"]
                                                      if r["unit"] == "Mcal"],
                               "criteria": {k: criteria[k] for k in ("maintenance_energy", "growth_energy",
                                                                    "lactation_energy", "metabolizable_protein",
                                                                    "dry_matter")},
                               "context": context})
    atomic(evidence / "consolidado.json", {"protocol": summaries, "historical_energy": historical})
    for item in summaries:
        print(item["days"], "dias:", item["attempts"], "tentativas,", item["highs_repaired"], "reparos")
    for row in historical:
        print(row["instance"], row["standard"], row["method"], *(
            f"{key}={row['criteria'][key]['residual']:.6g} Mcal" for key in ("maintenance_energy", "growth_energy")))


if __name__ == "__main__":
    main()
