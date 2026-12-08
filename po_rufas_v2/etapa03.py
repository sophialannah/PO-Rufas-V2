"""CLI acadêmica para comparação isolada com HiGHS sequencial."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter

import numpy as np
import scipy

from docs.reconstrucao_v2.etapa01b.auditar import serializable, write_json

from .__main__ import measured, timings
from .applied import native_round, replay_nutrition
from .experiment import COST_TOLERANCE, INSTANCES, Instance, confirm_reference, validate
from .slp import LP_METHOD, LP_OPTIONS, MERIT_SCALE, POLICY, from_rufas, optimize
from .validation_02b import problem_key, verify_replay


BASE = Path("docs/reconstrucao_v2/etapa02b")
SLP = "HiGHS-SLP"
METHODS = ("SLSQP", "trust-constr", SLP)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def corpus():
    original = {name: Instance.load(name) for name in INSTANCES}
    extra = {
        path.stem: Instance(path.stem, path.read_bytes())
        for path in sorted((BASE / "instancias").glob("*.json"))
    }
    snapshots = {**original, **extra}
    keys = [problem_key(json.loads(instance.snapshot)) for instance in snapshots.values()]
    if len(keys) != 45 or len(set(keys)) != 45:
        raise RuntimeError("As 45 instâncias congeladas devem ser distintas.")
    contexts = {}
    for path in (BASE / "cenarios").glob("*/captura/telemetria.json"):
        for group in load(path):
            last = group["attempts"][-1]
            contexts[problem_key(last["instance"])] = group
    if not all(key in contexts for key in keys):
        raise RuntimeError("Há uma instância sem proveniência na telemetria.")
    return snapshots, contexts


def native_assessment(problem, ration, context):
    if not context or not ration or min(ration.values()) < 0 or sum(ration.values()) <= 0:
        return None
    return replay_nutrition(problem, ration, context)


def slp_run(instance):
    start = perf_counter()
    model = from_rufas(instance.prepare())
    prepared = perf_counter()
    result = optimize(model)
    solved = perf_counter()
    x = result["x"]
    problem = instance.prepare()
    raw = validate(problem, x)
    ration = native_round(problem, x)
    rounded = validate(problem, list(ration.values()))
    end = perf_counter()
    return serializable({
        "method": SLP, "raw": raw, "rounded": rounded,
        "result": {"success": result["termination"] == "convergente_viavel",
                   "status": result["termination"], "nit": result["iterations"], "x": x},
        "time": {"preparation": prepared - start, "solver": solved - prepared,
                 "validation": end - solved, "total": end - start},
        "slp": result,
    })


def audit_trace(instance, trace, context):
    problem = instance.prepare()
    for entry in trace:
        if "candidate" not in entry:
            continue
        candidate = np.array(entry["candidate"])
        ration = native_round(problem, candidate)
        np.testing.assert_array_equal(list(ration.values()), entry["rounded"])
        entry["native_nutrition"] = serializable(native_assessment(problem, ration, context))


def solve_case(instance, group, methods, repeats):
    context = group.get("application", {}).get("animals")

    def run(method):
        result = slp_run(instance) if method == SLP else measured(instance, method)
        if method == "SLSQP":
            if instance.identifier in INSTANCES:
                confirm_reference(instance, result)
            else:
                verify_replay(result, group["attempts"][-1])
        return result

    for method in methods:
        run(method)
    samples = {method: [] for method in methods}
    first = {}
    for repetition in range(repeats):
        offset = repetition % len(methods)
        order = methods[offset:] + methods[:offset]
        for method in order:
            result = run(method)
            if method not in first:
                first[method] = result
            samples[method].append({
                "time": result["time"], "status": result["result"]["status"],
                "cost": result["raw"]["independent_cost"], "feasible": result["raw"]["feasible"],
                "rounded_feasible": result["rounded"]["feasible"], "iterations": result["result"]["nit"],
            })
    for method, result in first.items():
        problem = instance.prepare()
        vector = np.asarray(result["result"]["x"], dtype=float)
        ration = native_round(problem, vector)
        result["native_nutrition"] = serializable(native_assessment(problem, ration, context))
        result["timing_summary"] = timings(samples[method])
        if method == SLP:
            audit_trace(instance, result["slp"]["trace"], context)
            result["slp"]["constraint_names"] = [item["name"] for item in problem.data["constraints"]]
    data = json.loads(instance.snapshot)
    return {
        "instance": instance.identifier, "sha256": instance.sha256,
        "split": "desenvolvimento" if instance.identifier in INSTANCES else "validacao",
        "standard": data["standard"], "category": data["category"],
        "methods": first, "samples": samples,
    }


def print_case(case, show_trace=False):
    for method, result in case["methods"].items():
        approved = result["native_nutrition"]
        print(
            f"{method} | {case['instance']} | USD/animal/dia {result['raw']['independent_cost']:.12g} | "
            f"bruto {result['raw']['feasible']} | arredondado {result['rounded']['feasible']} | "
            f"nutrição {approved['approved'] if approved else 'indisponível'} | "
            f"convergência {result['result']['success']} ({result['result']['status']}) | "
            f"{result['timing_summary']['solver']['median']:.5f} s | {result['result']['nit']} iter.",
            flush=True,
        )
        if show_trace and method == SLP:
            for row in result["slp"]["trace"]:
                print(f"  {row['iteration']} {row['phase']} raio={row['radius']:.3g} "
                      f"LP={row['highs_status']} {row['reason']} melhor={row['best_cost']}")


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(key for row in rows for key in row)))
        writer.writeheader()
        writer.writerows(rows)


def consolidate(folder, cases):
    rows, telemetry = [], []
    for case in cases:
        for method, result in case["methods"].items():
            approved = result["native_nutrition"]
            rows.append({
                **{field: case[field] for field in ("instance", "split", "category", "standard")},
                "method": method, "cost": result["raw"]["independent_cost"],
                "rounded_cost": result["rounded"]["independent_cost"], "feasible": result["raw"]["feasible"],
                "rounded_feasible": result["rounded"]["feasible"],
                "approval": approved["approved"] if approved else None,
                "converged": result["result"]["success"], "status": result["result"]["status"],
                "iterations": result["result"]["nit"], "seconds": result["timing_summary"]["solver"]["median"],
                "iqr": result["timing_summary"]["solver"]["iqr"],
                **(result["slp"]["counters"] if method == SLP else {}),
            })
            if method != SLP:
                continue
            for row in result["slp"]["trace"]:
                telemetry.append({
                    "instance": case["instance"], "termination": result["slp"]["termination"],
                    **{key: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value
                       for key, value in row.items()},
                })
    write_csv(folder / "resumo.csv", rows)
    write_csv(folder / "iteracoes.csv", telemetry)
    grouped = {}
    for method in METHODS:
        values = [r for r in rows if r["method"] == method]
        if not values:
            continue
        grouped[method] = {
            "instances": len(values), "raw_feasible": sum(r["feasible"] for r in values),
            "rounded_feasible": sum(r["rounded_feasible"] for r in values),
            "native_evaluated": sum(r["approval"] is not None for r in values),
            "native_approved": sum(r["approval"] is True for r in values),
            "converged": sum(r["converged"] for r in values),
            "feasible_without_convergence": sum(r["feasible"] and not r["converged"] for r in values),
            "statuses": dict(Counter(str(r["status"]) for r in values)),
            "median_of_solver_medians": median(r["seconds"] for r in values),
        }
    economic = {}
    for left, right in (("SLSQP", SLP), ("trust-constr", SLP), ("SLSQP", "trust-constr")):
        for phase in ("raw", "rounded"):
            deltas = []
            excluded = Counter()
            for case in cases:
                if left not in case["methods"] or right not in case["methods"]:
                    continue
                a, b = (case["methods"][method][phase] for method in (left, right))
                if a["feasible"] and b["feasible"]:
                    deltas.append(b["independent_cost"] - a["independent_cost"])
                else:
                    excluded["both" if not a["feasible"] and not b["feasible"]
                             else left if not a["feasible"] else right] += 1
            economic[f"{left}__{right}__{phase}"] = {
                "pairs": len(deltas), "left_cheaper": sum(d > COST_TOLERANCE for d in deltas),
                "right_cheaper": sum(d < -COST_TOLERANCE for d in deltas),
                "equivalent": sum(abs(d) <= COST_TOLERANCE for d in deltas),
                "median_right_minus_left": median(deltas) if deltas else None, "excluded": dict(excluded),
            }
    write_json(folder / "agregados.json", {"methods": grouped, "economic": economic})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("resolver", "comparar", "validar"))
    parser.add_argument("--instancia", default="nrc-automatico")
    parser.add_argument("--metodo", choices=METHODS, default=SLP)
    parser.add_argument("--repeticoes", type=int, default=5)
    parser.add_argument("--saida", type=Path)
    parser.add_argument("--iteracoes", action="store_true")
    parser.add_argument("--vetor", type=json.loads)
    args = parser.parse_args()
    snapshots, contexts = corpus()
    if args.instancia != "todas" and args.instancia not in snapshots:
        parser.error("Instância desconhecida.")
    if args.action == "validar":
        if args.vetor is None or args.instancia == "todas":
            parser.error("Informe uma instância e --vetor.")
        print(json.dumps(serializable(validate(snapshots[args.instancia].prepare(), args.vetor)), ensure_ascii=False))
        return
    if args.repeticoes < 1:
        parser.error("--repeticoes deve ser positivo.")
    selected = snapshots if args.instancia == "todas" else {args.instancia: snapshots[args.instancia]}
    if args.saida:
        args.saida.mkdir(parents=True, exist_ok=False)
        write_json(args.saida / "ambiente.json", {
            "python": sys.version, "scipy": scipy.__version__, "numpy": np.__version__, "platform": platform.platform(),
            "command": sys.argv, "lp_method": LP_METHOD, "lp_options": LP_OPTIONS, "policy": POLICY,
            "merit_scale": MERIT_SCALE, "repetitions": args.repeticoes,
            "files_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                             for path in Path(__file__).parent.glob("*.py")},
            "instance_sha256": {name: instance.sha256 for name, instance in selected.items()},
        })
    methods = METHODS if args.action == "comparar" else (args.metodo,)
    cases = []
    for instance in selected.values():
        group = contexts[problem_key(json.loads(instance.snapshot))]
        case = solve_case(instance, group, methods, args.repeticoes)
        if args.saida:
            write_json(args.saida / f"{instance.identifier}.json", case)
        cases.append(case)
        print_case(case, args.iteracoes)
    if args.saida:
        consolidate(args.saida, cases)


if __name__ == "__main__":
    main()
