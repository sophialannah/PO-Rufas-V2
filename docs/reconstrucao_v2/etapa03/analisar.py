"""Summarize the archived comparison by split and scientific scenario."""

import argparse
from collections import Counter
from pathlib import Path
from statistics import median

from docs.reconstrucao_v2.etapa01b.auditar import write_json
from po_rufas_v2.etapa03 import METHODS, SLP, load
from po_rufas_v2.experiment import COST_TOLERANCE


def compare(cases, left, right, phase):
    pairs = []
    excluded = Counter()
    for case in cases:
        a, b = (case["methods"][method][phase] for method in (left, right))
        if a["feasible"] and b["feasible"]:
            pairs.append({"instance": case["instance"], "left": a["independent_cost"],
                          "right": b["independent_cost"], "delta": b["independent_cost"] - a["independent_cost"]})
        else:
            excluded["ambos" if not a["feasible"] and not b["feasible"]
                     else left if not a["feasible"] else right] += 1
    return {
        "pairs": pairs, "excluded": dict(excluded),
        "left_cheaper": sum(row["delta"] > COST_TOLERANCE for row in pairs),
        "right_cheaper": sum(row["delta"] < -COST_TOLERANCE for row in pairs),
        "equivalent": sum(abs(row["delta"]) <= COST_TOLERANCE for row in pairs),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    metadata = load(folder / "ambiente.json")
    cases = [load(folder / f"{name}.json") for name in metadata["instance_sha256"]]
    groups = {
        "desenvolvimento": [case for case in cases if case["split"] == "desenvolvimento"],
        "validacao": [case for case in cases if case["split"] == "validacao"],
        "nrc_automatico": [case for case in cases if case["instance"].startswith("nrc-automatico")],
        "nrc_definido": [case for case in cases if case["standard"] == "NRC"
                        and not case["instance"].startswith("nrc-automatico")],
        "nasem": [case for case in cases if case["standard"] == "NASEM"],
    }
    group_results = {}
    for name, subset in groups.items():
        group_results[name] = {
            method: {
                "raw": sum(case["methods"][method]["raw"]["feasible"] for case in subset),
                "rounded": sum(case["methods"][method]["rounded"]["feasible"] for case in subset),
                "converged": sum(case["methods"][method]["result"]["success"] for case in subset),
                "median_seconds": median(case["methods"][method]["timing_summary"]["solver"]["median"] for case in subset),
                "median_iqr": median(case["methods"][method]["timing_summary"]["solver"]["iqr"] for case in subset),
            } for method in METHODS
        }
    slp = [case["methods"][SLP]["slp"] for case in cases]
    trace = [row for result in slp for row in result["trace"]]
    counters = {
        key: sum(result["counters"][key] for result in slp) for key in slp[0]["counters"]
    }
    counters.update({
        "crossed_branch": sum(row.get("crossed_branch", False) for row in trace),
        "crossed_branch_accepted": sum(row.get("crossed_branch", False) and row["accepted"] for row in trace),
        "rejected_infeasible_during_cost": sum(
            row["phase"] == "custo" and row["reason"] == "candidata_inviavel" for row in trace
        ),
        "best_safe_alternative_exists": sum(
            result["best_with_feasible_rounding"] is not None for result in slp
        ),
        "candidates_with_nutrition": sum(row.get("native_nutrition") is not None for row in trace),
        "candidates_nutrition_approved": sum(
            row["native_nutrition"]["approved"] for row in trace if row.get("native_nutrition") is not None
        ),
    })
    economic = {
        f"{name}__{ref}__{phase}": compare(subset, ref, SLP, phase)
        for name, subset in {"todos": cases, "validacao": groups["validacao"]}.items()
        for ref in ("SLSQP", "trust-constr") for phase in ("raw", "rounded")
    }
    write_json(folder / "diagnosticos.json", {"groups": group_results, "slp": counters, "economic": economic})


if __name__ == "__main__":
    main()
