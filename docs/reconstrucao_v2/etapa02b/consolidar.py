"""Aggregate measurements by scenario, animal category and solver."""

from collections import Counter, defaultdict
import argparse
import csv
import json
from pathlib import Path
from statistics import median

from docs.reconstrucao_v2.etapa01b.auditar import write_json
from po_rufas_v2.applied import native_round, replay_nutrition
from po_rufas_v2.experiment import COST_TOLERANCE, METHODS, Instance


BASE = Path(__file__).parent
SCENARIOS = ("nrc-automatico", "nrc", "nasem")


def scenario(record):
    return next(name for name in SCENARIOS if record["id"].startswith(name + "-"))


def counts(rows):
    evaluations = [row["candidate_nutrition"] for row in rows]
    return {
        "instances": len(rows),
        "converged": sum(row["samples"][0]["result"]["success"] for row in rows),
        "raw_feasible": sum(row["samples"][0]["raw"]["feasible"] for row in rows),
        "rounded_feasible": sum(row["samples"][0]["rounded"]["feasible"] for row in rows),
        "evaluated_native_context": sum(item is not None for item in evaluations),
        "approved_native_context": sum(item["approved"] for item in evaluations if item is not None),
        "median_solver_s": median(row["timings"]["solver"]["median"] for row in rows),
        "median_solver_iqr_s": median(row["timings"]["solver"]["iqr"] for row in rows),
    }


def compare_costs(records, kind):
    differences = []
    for record in records:
        left, right = [record["methods"][method]["samples"][0][kind] for method in METHODS]
        if left["feasible"] and right["feasible"]:
            differences.append(right["independent_cost"] - left["independent_cost"])
    return {
        "comparable": len(differences),
        "slsqp_cheaper": sum(delta > COST_TOLERANCE for delta in differences),
        "trust_cheaper": sum(delta < -COST_TOLERANCE for delta in differences),
        "equivalent": sum(abs(delta) <= COST_TOLERANCE for delta in differences),
        "median_delta_usd": median(differences) if differences else None,
    }


def replay_all_physical_diets(base, records):
    capture = {
        setting: {(group["date"], group["pen"]): group
                  for group in json.loads((base / f"cenarios/{setting}/captura/telemetria.json").read_text(encoding="utf-8"))}
        for setting in SCENARIOS
    }
    rows = []
    for record in records:
        identifier = record["id"]
        problem = Instance(identifier, (base / "instancias" / f"{identifier}.json").read_bytes()).prepare()
        group = capture[scenario(record)][record["date"], record["pen"]]
        application = group.get("application")
        for method, item in record["methods"].items():
            run = item["samples"][0]
            ration = native_round(problem, run["result"]["x"])
            nutrition = None
            if application and min(ration.values()) >= 0 and sum(ration.values()) > 0:
                nutrition = replay_nutrition(problem, ration, application["animals"])
            if item["candidate_nutrition"] is not None:
                assert item["candidate_nutrition"] == nutrition
            rows.append({
                "id": identifier, "method": method, "rounded_math_feasible": run["rounded"]["feasible"],
                "nutrition": nutrition,
                "unavailable_reason": (
                    None if nutrition else "no_new_application_context" if not application else "nonphysical_ration"
                ),
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=BASE)
    base = parser.parse_args().saida
    records = json.loads((base / "resultados.json").read_text(encoding="utf-8"))["records"]
    groups = defaultdict(list)
    for record in records:
        for method in METHODS:
            groups[(scenario(record), record["category"], method)].append(record["methods"][method])
    rows = [
        {"scenario": setting, "category": category, "method": method, **counts(items)}
        for (setting, category, method), items in sorted(groups.items())
    ]
    with (base / "agregados.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    comparisons = {}
    for setting in (*SCENARIOS, "todos"):
        subset = [record for record in records if setting == "todos" or scenario(record) == setting]
        comparisons[setting] = {
            "instances": len(subset),
            "raw": compare_costs(subset, "raw"),
            "rounded": compare_costs(subset, "rounded"),
            "native_selection": dict(Counter(record["native"]["selection"] for record in subset)),
            "native_context_replays": sum(record["native"]["exact_context_replay"] is True for record in subset),
            "native_context_approved": sum(
                record["native"]["exact_context_replay"] is True and record["native"]["native_approval"]
                for record in subset
            ),
            "calcium_certificates": sum(record["calcium_certificate"]["certifies_infeasibility"] for record in subset),
            "methods": {method: counts([record["methods"][method] for record in subset]) for method in METHODS},
        }
    write_json(base / "agregados.json", comparisons)
    write_json(base / "pareceres-candidatas.json", replay_all_physical_diets(base, records))
    reference = json.loads((base / "referencia-aplicada.json").read_text(encoding="utf-8"))
    historical = json.loads((BASE.parent / "etapa02a/resultados.json").read_text(encoding="utf-8"))
    native = next(case for case in historical["scenarios"] if case["instance"] == "nrc-automatico")
    problem = Instance.load("nrc-automatico").prepare()
    comparison = {}
    for method in METHODS:
        run = native["runs"][method][0]
        ration = native_round(problem, run["result"]["x"])
        comparison[method] = {
            "ration": ration, "rounded_math_feasible": run["rounded"]["feasible"],
            "nutrition": replay_nutrition(problem, ration, reference["group"]["application"]["animals"]),
            "applied_by_native": method == "SLSQP",
        }
    write_json(base / "pareceres-referencia-nrc.json", comparison)


if __name__ == "__main__":
    main()
