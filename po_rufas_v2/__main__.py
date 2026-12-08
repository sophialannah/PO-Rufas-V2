"""Run Experimento A from PowerShell or any terminal."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
import warnings

import numpy as np
import scipy

from .experiment import (
    COST_TOLERANCE, INSTANCES, METHODS, TOLERANCE, TRUST_OPTIONS, Instance,
    calcium_box_certificate, confirm_reference, derivative_diagnostics, segment_diagnostics, solve, validate,
)

NUTRIENT_UNITS = {
    "metabolizable_energy": "Mcal", "maintenance_energy": "Mcal", "growth_energy": "Mcal",
    "pregnancy_energy": "Mcal", "lactation_energy": "Mcal", "activity_energy": "Mcal",
    "digestible_energy_supply": "Mcal", "metabolizable_protein": "g", "calcium": "g",
    "phosphorus": "g", "process_based_phosphorus": "g", "wet_matter": "kg MN",
    "potassium_supply": "kg de K", "nitrogen_supply": "kg de N",
}


def measured(instance, method, start=None):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        run = solve(instance, method, start)
    run["warnings"] = sorted({f"{item.category.__name__}: {item.message}" for item in caught})
    return run


def timings(runs):
    metrics = {}
    for key in runs[0]["time"]:
        values = [run["time"][key] for run in runs]
        q1, q3 = np.quantile(values, [0.25, 0.75])
        metrics[key] = dict(median=median(values), min=min(values), max=max(values), iqr=float(q3 - q1))
    return metrics


def comparison(runs):
    if set(runs) != set(METHODS):
        return None
    native, alternative = (runs[method][0] for method in METHODS)
    left, right = (run["raw"] for run in (native, alternative))
    delta = right["independent_cost"] - left["independent_cost"]
    comparable = left["feasible"] and right["feasible"]
    return {
        "numerical_delta_trust_minus_slsqp": delta,
        "comparable": comparable,
        "relative_delta": delta / left["independent_cost"] if comparable and left["independent_cost"] > 0 else None,
        "equivalent_economic": abs(delta) <= COST_TOLERANCE if comparable else None,
        "max_abs_vector_delta_kg_ms": float(np.max(np.abs(np.subtract(
            alternative["result"]["x"], native["result"]["x"],
        )))),
        "ingredient_deltas": [
            {"id": a["id"], "kg_ms_delta": b["kg_ms"] - a["kg_ms"],
             "cost_usd_delta": b["custo_usd"] - a["custo_usd"]}
            for a, b in zip(left["ingredients"], right["ingredients"])
        ],
        "residual_deltas": [
            {"name": a["name"], "unit": a["unit"],
             "delta": b["residual"] - a["residual"] if a["residual"] is not None and b["residual"] is not None else None}
            for a, b in zip(left["residuals"], right["residuals"])
        ],
    }


def run_experiment(identifiers, methods, repeats, diagnostics=False):
    instances = [Instance.load(name) for name in identifiers]
    warmups = {}
    for instance in instances:
        native = measured(instance, "SLSQP")
        confirm_reference(instance, native)
        warmups[instance.identifier] = {"SLSQP": native}
    scenarios = []
    for instance in instances:
        identifier = instance.identifier
        runs = {method: [] for method in methods}
        if "trust-constr" in methods:
            warmups[identifier]["trust-constr"] = measured(instance, "trust-constr")
        for repetition in range(repeats):
            for method in methods if repetition % 2 == 0 else reversed(methods):
                record = measured(instance, method)
                if method == "SLSQP":
                    confirm_reference(instance, record)
                runs[method].append(record)
        scenario = {
            "instance": identifier, "sha256": instance.sha256,
            "input": json.loads(instance.snapshot), "warmups": warmups[identifier],
            "runs": runs, "timings": {method: timings(values) for method, values in runs.items()},
            "comparison": comparison(runs),
        }
        if diagnostics and set(methods) == set(METHODS):
            original, alternative = (runs[method][0]["result"]["x"] for method in METHODS)
            scenario["diagnostics"] = {
                "slsqp_from_trust": measured(instance, "SLSQP", alternative),
                "trust_from_slsqp": measured(instance, "trust-constr", original),
                "derivatives_at_x0": derivative_diagnostics(instance.prepare(), scenario["input"]["x0"]),
                "derivatives_at_slsqp": derivative_diagnostics(instance.prepare(), original),
                "derivatives_at_trust": derivative_diagnostics(instance.prepare(), alternative),
                "calcium_box": calcium_box_certificate(instance.prepare()),
                "segment_towards_slsqp": segment_diagnostics(instance, alternative, original),
            }
        scenarios.append(scenario)
    return scenarios


def table_records(scenarios):
    tables = {key: [] for key in ("resumo", "ingredientes", "restricoes", "nutrientes", "diferencas", "residuos-delta", "repeticoes")}
    for scenario in scenarios:
        metadata = scenario["input"]
        instance = scenario["instance"]
        diff = scenario["comparison"]
        if diff:
            tables["diferencas"].extend({"instancia": instance, **item} for item in diff["ingredient_deltas"])
            tables["residuos-delta"].extend({"instancia": instance, **item} for item in diff["residual_deltas"])
        for method, runs in scenario["runs"].items():
            common = {"instancia": instance, "categoria": metadata["category"], "padrao": metadata["standard"], "metodo": method}
            first = runs[0]
            result, raw = first["result"], first["raw"]
            tables["resumo"].append({
                **common, "custo_usd_animal_dia": raw["independent_cost"], "viavel": raw["feasible"],
                "viavel_estrito": raw["strictly_feasible"], "aprovacao_nutricional": raw["nutrition_at_pen_means"]["approved"],
                "viavel_arredondado": first["rounded"]["feasible"],
                "aprovacao_arredondado": first["rounded"]["nutrition_at_pen_means"]["approved"],
                "convergiu": result["success"], "status": result["status"], "iteracoes": result.get("nit"),
                "avaliacoes_objetivo": result.get("nfev"), "violacao_normalizada": raw["max_normalized_violation"],
                **{f"max_{unit}": value for unit, value in raw["max_violation_by_unit"].items()},
                "solver_mediana_s": scenario["timings"][method]["solver"]["median"],
                "solver_iqr_s": scenario["timings"][method]["solver"]["iqr"],
                "repeticoes": len(runs),
            })
            for kind in ("raw", "rounded"):
                valid = first[kind]
                identity = {**common, "vetor": kind}
                tables["ingredientes"].extend({**identity, **item} for item in valid["ingredients"])
                tables["restricoes"].extend({**identity, **item} for item in valid["residuals"])
                for source, metrics in (
                    ("exigencia", valid["requirements"]),
                    ("oferta", valid["nutrition_at_pen_means"].get("supply", {})),
                ):
                    tables["nutrientes"].extend(
                        {**identity, "origem": source, "campo": field, "valor": value,
                         "unidade_animal_dia": NUTRIENT_UNITS.get(field, "kg MS")}
                        for field, value in metrics.items() if not isinstance(value, dict)
                    )
                    amino = metrics.get("essential_amino_acids", {})
                    tables["nutrientes"].extend(
                        {**identity, "origem": source, "campo": f"amino.{field}", "valor": value,
                         "unidade_animal_dia": "g"}
                        for field, value in amino.items()
                    )
            for number, run in enumerate(runs, 1):
                r = run["result"]
                tables["repeticoes"].append({
                    **common, "repeticao": number, "custo": run["raw"]["independent_cost"],
                    "viavel": run["raw"]["feasible"], "sucesso": r["success"],
                    "status": r["status"], "nit": r.get("nit"), "nfev": r.get("nfev"), **run["time"],
                })
    return tables


def export(folder, scenarios):
    folder.mkdir(parents=True, exist_ok=True)
    repo = Path(__file__).resolve().parents[1]
    revision = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    runtime = {
        "revision": revision, "python": sys.version, "scipy": scipy.__version__, "numpy": np.__version__,
        "platform": platform.platform(), "seed": 42, "command": sys.argv,
        "thread_environment": {
            key: os.environ.get(key) for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
        },
        "code_sha256": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in Path(__file__).parent.glob("*.py")
        },
        "validation_tolerances": TOLERANCE, "cost_tolerance": COST_TOLERANCE,
        "trust_options": TRUST_OPTIONS,
    }
    (folder / "resultados.json").write_text(
        json.dumps({"runtime": runtime, "scenarios": scenarios}, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    for key, records in table_records(scenarios).items():
        if records:
            with (folder / f"{key}.csv").open("w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in records for k in row)))
                writer.writeheader()
                writer.writerows(records)


def print_results(scenarios):
    for row in table_records(scenarios)["resumo"]:
        violations = ", ".join(f"{unit} {row[f'max_{unit}']:.3g}" for unit in TOLERANCE)
        print(
            f"{row['instancia']} | {row['metodo']} | USD/animal/dia {row['custo_usd_animal_dia']:.12g} | "
            f"status {row['status']} | convergiu {row['convergiu']} | viável {row['viavel']} | "
            f"parecer nutricional {row['aprovacao_nutricional']} | iter. {row['iteracoes']} | "
            f"mediana {row['solver_mediana_s']:.6f} s | violações máx. {violations}"
        )
    for scenario in scenarios:
        diff = scenario["comparison"]
        if diff and diff["comparable"]:
            print(f"{scenario['instance']} | diferença Trust − SLSQP = {diff['numerical_delta_trust_minus_slsqp']:+.12g} USD/animal/dia")
        elif diff:
            print(f"{scenario['instance']} | comparação econômica indisponível: falta um par viável.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("resolver", "comparar"):
        command = actions.add_parser(action)
        command.add_argument("--instancia", choices=(*INSTANCES, "todas"), default=INSTANCES[0])
        command.add_argument("--repeticoes", type=int, default=5)
        command.add_argument("--saida", type=Path)
        if action == "resolver":
            command.add_argument("--metodo", choices=METHODS, required=True)
        else:
            command.add_argument("--diagnosticos", action="store_true")
    assess = actions.add_parser("avaliar")
    assess.add_argument("--instancia", choices=INSTANCES, required=True)
    assess.add_argument("--vetor", type=json.loads, required=True)
    args = parser.parse_args()
    if args.action == "avaliar":
        print(json.dumps(validate(Instance.load(args.instancia).prepare(), args.vetor), ensure_ascii=False, indent=2))
        return
    if args.repeticoes < 1:
        parser.error("--repeticoes deve ser positivo")
    identifiers = INSTANCES if args.instancia == "todas" else (args.instancia,)
    methods = (args.metodo,) if args.action == "resolver" else METHODS
    scenarios = run_experiment(identifiers, methods, args.repeticoes, getattr(args, "diagnosticos", False))
    print_results(scenarios)
    if args.saida:
        export(args.saida, scenarios)


if __name__ == "__main__":
    main()
