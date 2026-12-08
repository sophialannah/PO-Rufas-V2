"""Reproduce the standard-specific nutrition criteria on frozen observations."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from RUFAS.biophysical.animal.data_types.animal_combination import AnimalCombination
from RUFAS.biophysical.animal.nutrients.nutrition_evaluator import NutritionEvaluator
from RUFAS.biophysical.animal.nutrients.nutrition_supply_calculator import NutritionSupplyCalculator

from po_rufas_v2.etapa03 import load
from po_rufas_v2.etapa04 import atomic
from po_rufas_v2.experiment import Instance

from .dinamica import BASE


def diagnose(job, result):
    data = job["attempt"]["instance"]
    group = job["group"]
    problem = Instance(job["id"], json.dumps(data).encode()).prepare()
    config = problem.config

    class Supply(NutritionSupplyCalculator):
        nutrient_standard = config.nutrient_standard

    context = group.get("application", {}).get("animals", [])
    is_lactating = config.animal_combination is AnimalCombination.LAC_COW
    high = result["highs"]
    repair = high["repair"] or {}
    diagnostics = {}
    for label, record in (("nativa_aplicada", result["applied_native"]),
                          ("highs_hipotetica", repair.get("diagnostic", high["diagnostic"]))):
        ration = {int(key): qty for key, qty in record["ration"].items()}
        criteria = record["criteria"]
        if criteria is None:
            diagnostics[label] = {"available": False}
            continue
        individual = []
        for animal in context:
            supply = Supply.calculate_nutrient_supply(
                config.feeds_used, ration, animal["body_weight"], animal["enteric_methane"], animal["urinary_nitrogen"])
            approved, residuals = NutritionEvaluator.evaluate_nutrition_supply(config.animal_requirements, supply, is_lactating)
            individual.append({"animal_context": animal, "residuals_against_pen_requirements": asdict(residuals),
                               "diagnostic_pass_against_pen_requirements": approved})
        diagnostics[label] = {
            "available": True, "official": record["opinion"]["approved"], "criteria": criteria,
            "stock_feasible": record["stock"]["feasible"] if record["stock"] is not None else None,
            "individual_offers_against_group_requirements": individual,
            "structural_zeros": [name for name in ("maintenance_energy", "growth_energy")
                                 if data["standard"] == "NASEM" and criteria[name]["observed"] == 0],
            "fat_below_ceiling_but_rejected": criteria["fat_percent"]["residual"] > 0
            and criteria["fat_percent"]["official_pass"] is False,
        }
    diagnostics["highs_hipotetica"]["mathematical_viable"] = (repair.get("after") or high["rounded"])["feasible"]
    return {"id": job["id"], "date": group["date"], "pen": group["pen"], "category": data["category"],
            "configured_standard": "NASEM", "actual_standard": data["standard"],
            "required_maintenance_and_activity_mcal": config.animal_requirements.maintenance_energy
            + config.animal_requirements.activity_energy,
            "solver_energy_rows": [r["name"] for r in high["rounded"]["residuals"] if r["unit"] == "Mcal"],
            "diagnostics": diagnostics}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=BASE / "resultados")
    args = parser.parse_args()
    for folder in sorted(args.saida.glob("*d")):
        report = []
        for result_path in sorted(folder.glob("grupo-*-resultado.json")):
            result = load(result_path)
            if "error" not in result:
                report.append(diagnose(load(folder / f"{result['id']}-entrada.json"), result))
        atomic(folder / "diagnostico-nutricional.json", report)
        for row in report:
            diag = row["diagnostics"]["highs_hipotetica"]
            if diag["available"]:
                print(row["date"], row["pen"], row["actual_standard"],
                      *(f"{key}={diag['criteria'][key]['residual']:.7g} Mcal"
                        for key in ("maintenance_energy", "growth_energy")),
                      f"parecer={diag['official']}")


if __name__ == "__main__":
    main()
