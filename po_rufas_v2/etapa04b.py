"""Frozen pre-integration comparison and observational diagnostics."""

import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from RUFAS.biophysical.animal.animal_module_constants import AnimalModuleConstants as Constants

from .applied import native_round
from .etapa03 import METHODS, SLP, corpus, load, native_assessment, solve_case, write_csv
from .etapa04 import BASE, atomic, verify_transaction
from .experiment import Instance, validate
from .operational import GRID, daily_replay, herd_request, nutrition_reasons, policies
from .slp import MERIT_SCALE, box_certificate, feasible, from_rufas, violations
from .validation_02b import problem_key


FOLDER = BASE.parent / "etapa04b"
SEARCH = {"radius": 24, "width": 16, "evaluations": 4096, "seconds": 2.0}


def adaptive_repair(problem, vector, *, radius=SEARCH["radius"], width=SEARCH["width"],
                    evaluations=SEARCH["evaluations"], seconds=SEARCH["seconds"]):
    """Explore coordinated integer moves ranked by original residuals."""
    start = perf_counter()
    rounded = np.array(list(native_round(problem, np.asarray(vector)).values()))
    model = from_rufas(problem)
    if box_certificate(model):
        return {"status": "certified", "checked": 0}

    origin = np.rint(rounded * GRID).astype(np.int64)
    zero = tuple(0 for _ in origin)
    frontier = [zero]
    seen = {zero}
    checked = 0
    cost = model.prices @ rounded
    scales = np.array([MERIT_SCALE[unit] for unit in model.units])
    stop = "radius_limit"
    for distance in range(1, radius + 1):
        scored = []
        winners = []
        for base in frontier:
            for index in range(len(origin)):
                for step in (-1, 1):
                    if base[index] * step < 0:
                        continue
                    key = base[:index] + (base[index] + step,) + base[index + 1:]
                    if key in seen:
                        continue
                    seen.add(key)
                    candidate = (origin + key) / GRID
                    if np.any(candidate < np.maximum(0, model.bounds[:, 0])) or np.any(candidate > model.bounds[:, 1]):
                        continue
                    if checked >= evaluations or perf_counter() - start >= seconds:
                        return {"status": "budget_limit", "checked": checked, "radius": distance}
                    checked += 1
                    with np.errstate(all="ignore"):
                        try:
                            residuals = model.residuals(candidate)
                        except (ArithmeticError, ValueError):
                            continue
                    if not np.isfinite(residuals).all():
                        continue
                    delta_cost = abs(model.prices @ candidate - cost)
                    if feasible(model, candidate, residuals):
                        winners.append((delta_cost, key, candidate))
                    scored.append((float(sum(violations(model, residuals) / scales)), delta_cost, key))
        if winners:
            _, key, candidate = min(winners, key=lambda row: row[:2])
            applied = list(native_round(problem, candidate).values())
            after = validate(problem, applied)
            if after["feasible"]:
                return {"status": "repaired", "checked": checked, "radius": distance, "ticks": key,
                        "after": after, "seconds": perf_counter() - start}
        frontier = [key for _, _, key in sorted(scored)[:width]]
        if not frontier:
            stop = "empty_frontier"
            break
    return {"status": stop, "checked": checked}


def nutrient_rows(problem, opinion):
    if opinion is None:
        return None
    s = opinion["supply"]
    q = problem.config.animal_requirements
    dry = s["dry_matter"]
    percent = lambda name: s[name] / dry * 100 if dry else None
    criteria = (
        ("total_energy", "total_energy", max(s[k] for k in ("maintenance_energy", "lactation_energy", "growth_energy")), q.total_energy_requirement, "Mcal", ">=", "max(E manutenção, lactação, crescimento) − exigência total"),
        ("maintenance_energy", "activity_maintenance_energy", s["maintenance_energy"], q.activity_energy + q.maintenance_energy, "Mcal", ">=", "E manutenção − (atividade + manutenção)"),
        ("lactation_energy", "lactation_energy", s["lactation_energy"], q.lactation_energy + q.pregnancy_energy, "Mcal", ">=", "E lactação − (lactação + gestação)"),
        ("growth_energy", "growth_energy", s["growth_energy"], q.growth_energy, "Mcal", ">=", "E crescimento − exigência"),
        ("calcium", "calcium", s["calcium"], q.calcium, "g", ">=", "Ca ofertado − exigência"),
        ("phosphorus", "phosphorus", s["phosphorus"], max(q.phosphorus, q.process_based_phosphorus), "g", ">=", "P ofertado − máximo das duas exigências"),
        ("metabolizable_protein", "protein", s["metabolizable_protein"], [q.metabolizable_protein, q.metabolizable_protein * Constants.PROTEIN_UPPER_LIMIT_FACTOR], "g", "==", "desvio assinado do intervalo, zero dentro"),
        ("dry_matter", "dry_matter_intake", dry, [q.dry_matter * (1 - Constants.DMI_CONSTRAINT_FRACTION), q.dry_matter * (1 + Constants.DMI_CONSTRAINT_FRACTION)], "kg MS", "==", "desvio assinado do intervalo, zero dentro"),
        ("ndf_percent", "neutral_detergent_fiber", percent("ndf_supply"), [Constants.MINIMUM_RATION_NDF, Constants.MAXIMUM_RATION_NDF], "% MS", "==", "desvio assinado do intervalo de 100 FDN/MS"),
        ("forage_ndf_percent", "forage_neutral_detergent_fiber", percent("forage_ndf_supply"), Constants.MINIMUM_RATION_FORAGE_NDF, "% MS", ">=", "100 FDN forragem/MS − piso"),
        ("fat_percent", "fat", percent("fat_supply"), Constants.MAXIMUM_RATION_FAT, "% MS", "==", "teto − 100 gordura/MS"),
    )
    reasons = nutrition_reasons(opinion, problem.data["category"])
    return {name: {"observed": value, "required": target, "unit": unit, "formula": formula,
                   "comparison_to_zero": op, "tolerance": 0, "residual": opinion["evaluation"][name],
                   "official_pass": None if opinion["evaluation"][name] is None else name not in reasons,
                   "source": "RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py",
                   "function": "_calculate_" + function + ("" if name == "dry_matter" else "_supplied")}
            for name, function, value, target, unit, op, formula in criteria}


def observer_candidate(snapshot, result):
    """Return detached data for analysis, with no live simulator references."""
    return json.loads(json.dumps({"snapshot": json.loads(snapshot), "candidate": result}))


def audit_case(instance, group, case, state=None):
    problem = instance.prepare()
    model = from_rufas(problem)
    context = group.get("application", {}).get("animals")
    baseline = case["methods"][SLP]
    warm = baseline["slp"]["best_with_feasible_rounding"]
    enhanced = baseline.copy()
    if warm is not None:
        enhanced["result"] = baseline["result"] | {"x": warm}
        enhanced["raw"] = validate(problem, warm)
        enhanced["rounded"] = validate(problem, list(native_round(problem, np.asarray(warm)).values()))
        enhanced["native_nutrition"] = native_assessment(problem, native_round(problem, np.asarray(warm)), context)
    rows = []
    for method, result in [*case["methods"].items(), ("HiGHS-robusto", enhanced), ("HiGHS-reparo", baseline)]:
        x = result["result"]["x"]
        rounded = result["rounded"]
        opinion = result["native_nutrition"]
        repair_result = None
        if method == "HiGHS-reparo" and result["raw"]["feasible"] and not rounded["feasible"]:
            repair_result = adaptive_repair(problem, x)
        stock = None
        if state:
            if repair_result and repair_result.get("after"):
                rounded = repair_result["after"]
            ration = {row["id"]: row["kg_ms"] for row in rounded["ingredients"]}
            pen = str(group["pen"])
            pens = state["pens"] | {pen: state["pens"][pen] | {"ration": ration}}
            stock = daily_replay(state, herd_request(pens)) if min(ration.values()) >= 0 else None
        if repair_result and repair_result.get("after"):
            rounded = repair_result["after"]
            ration = {row["id"]: row["kg_ms"] for row in rounded["ingredients"]}
            opinion = native_assessment(problem, ration, context)
        bad = [row for row in rounded["residuals"] if row["violation"] is None or row["violation"] > row["tolerance"]]
        certified = bool(box_certificate(model))
        raw = result["raw"]["feasible"]
        applied = rounded["feasible"]
        reason = ("viavel" if applied else "certificado" if certified else "perda_no_arredondamento" if raw
                  else "vetor_bruto_inviavel")
        approval = opinion["approved"] if opinion else None
        stock_ok = stock["feasible"] if stock else None
        converged = result["result"]["success"]
        rows.append({"method": method, "x0": model.x0, "x": x, "bounds": model.bounds,
                     "prices": model.prices, "raw": result["raw"], "processed": rounded,
                     "violations": bad, "reason": reason, "certified": certified, "repair": repair_result,
                     "converged": converged, "solver_status": result["result"]["status"],
                     "solver_seconds": result["timing_summary"]["solver"]["median"],
                     "stock": stock, "official_nutrition": approval, "nutrition": nutrient_rows(problem, opinion),
                     "policy": policies(converged, applied, stock_ok, approval),
                     "branch_raw": model.branch(x),
                     "branch_processed": model.branch([row["kg_ms"] for row in rounded["ingredients"]])})
    return {"instance": instance.identifier, "category": case["category"], "standard": case["standard"],
            "split": "desenvolvimento-operacional" if state else case["split"], "rows": rows}


def run(out, scope):
    out.mkdir(parents=True, exist_ok=True)
    capture = BASE / "freestall-validado/captura/estado.json"
    tracked = [Path(__file__), capture, *sorted(Path("po_rufas_v2").glob("*.py"))]
    manifest = {"sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked}, "budget": SEARCH}
    checkpoint = out / "manifesto.json"
    if checkpoint.exists() and load(checkpoint) != manifest:
        raise ValueError("Checkpoint incompatível")
    atomic(checkpoint, manifest)
    data = load(capture)
    for state in data["transactions"]:
        verify_transaction(state)
    jobs = []
    if scope in ("operacional", "tudo"):
        for i, group in enumerate(data["groups"]):
            state = next(s for s in data["transactions"] if s["day"] == group["day"])
            name = f"freestall-dia{group['day']}-curral{group['pen']}-{i}"
            jobs.append((Instance(name, json.dumps(group["attempts"][-1]["instance"]).encode()), group, state))
    if scope in ("historico", "tudo"):
        instances, contexts = corpus()
        for instance in instances.values():
            jobs.append((instance, contexts[problem_key(json.loads(instance.snapshot))], None))
    for instance, group, state in jobs:
        path = out / f"caso-{instance.identifier}.json"
        if not path.exists():
            case = solve_case(instance, group, METHODS, 1)
            atomic(path, audit_case(instance, group, case, state))
        current = load(path)
        for row in current["rows"]:
            if state:
                fat = (row["nutrition"] or {}).get("fat_percent", {})
                print(f"{instance.identifier} | {row['method']} | {row['processed']['independent_cost']:.9g} "
                      f"USD/animal/dia | {row['reason']} | gordura={fat.get('observed')} % MS | "
                      f"parecer={row['official_nutrition']} | C={row['policy']['C']['accept_candidate']}")
        print(f"checkpoint {instance.identifier}", flush=True)
    table = []
    for path in sorted(out.glob("caso-*.json")):
        case = load(path)
        for row in case["rows"]:
            table.append({"instance": case["instance"], "split": case["split"], "method": row["method"],
                          "raw": row["raw"]["feasible"], "processed": row["processed"]["feasible"],
                          "converged": row["converged"], "official": row["official_nutrition"],
                          "reason": row["reason"], "repair": (row["repair"] or {}).get("status"),
                          "stock": row["stock"]["feasible"] if row["stock"] else None,
                          "raw_cost": row["raw"]["independent_cost"],
                          "processed_cost": row["processed"]["independent_cost"], "seconds": row["solver_seconds"],
                          **{key: value["accept_candidate"] for key, value in row["policy"].items()}})
    write_csv(out / "comparacao.csv", table)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=("operacional", "historico", "tudo"))
    parser.add_argument("--saida", type=Path, default=FOLDER / "evidencias")
    args = parser.parse_args()
    run(args.saida, args.scope)


if __name__ == "__main__":
    main()
