"""One-at-a-time perturbations of frozen RuFaS ration problems."""

import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from time import perf_counter
import warnings

import numpy as np
from scipy.optimize import Bounds, linprog, minimize

from docs.reconstrucao_v2.etapa05b.dinamica import BASE as DYNAMIC
from po_rufas_v2.applied import native_round
from po_rufas_v2.etapa03 import load, write_csv
from po_rufas_v2.etapa04 import atomic
from po_rufas_v2.etapa05a import stock_for
from po_rufas_v2.experiment import Instance, TRUST_OPTIONS, validate
from po_rufas_v2.slp import LP_METHOD, LP_OPTIONS, from_rufas, linearize, optimize, subproblem


OUT = Path("entrega_final/evidencias/sensibilidade")
METHODS = ("SLSQP", "trust-constr", "HiGHS-SLP")
PRICE = (-20, -10, -5, 5, 10, 20)
LIMIT = (-10, -5, 5, 10)
STOCK = (-50, -25, 25, 50)


def cases():
    nrc = Instance.load("nrc-automatico")
    job = load(DYNAMIC / "resultados/7d/grupo-002-tentativa-01-entrada.json")
    nasem = Instance("nasem-freestall-lactacao", json.dumps(job["attempt"]["instance"]).encode())
    return ((nrc, None), (nasem, job))


def parameters(problem):
    q = problem.config.animal_requirements
    config = problem.config
    zero = np.zeros(len(config.feeds_used))
    looked_up = {rule["fun"].__name__: rule["fun"] for rule in problem.rules}
    values = {
        "NE_total_constraint": q.total_energy_requirement,
        "NASEM_net_energy_constraint": q.total_energy_requirement,
        "NE_maintenance_and_activity_constraint": q.maintenance_energy + q.activity_energy,
        "NE_growth_constraint": q.growth_energy,
        "NE_lactation_constraint": q.lactation_energy + q.pregnancy_energy,
        "protein_constraint_lower": q.metabolizable_protein,
        "protein_constraint_upper": 1.5 * config.initial_protein_requirement,
        "calcium_constraint": q.calcium,
        "phosphorus_constraint": max(q.phosphorus, q.process_based_phosphorus),
        "DMI_constraint_lower": -looked_up["DMI_constraint_lower"](zero, config),
        "DMI_constraint_upper": looked_up["DMI_constraint_upper"](zero, config),
        "NDF_constraint_lower": 25., "NDF_constraint_upper": 45.,
        "forage_NDF_constraint": 15., "fat_constraint": 7.,
    }
    for name, value in values.items():
        if name in looked_up and value > 0:
            yield "restriction", name, value, LIMIT
    for i, (feed, (lower, upper)) in enumerate(zip(config.feeds_used, problem.bounds)):
        if feed.purchase_cost:
            yield "price", i, feed.purchase_cost, PRICE
        for kind, value in (("lower", lower), ("upper", upper)):
            if np.isfinite(value) and value > 0:
                yield kind, i, float(value), LIMIT


def changed_problem(instance, change):
    kind, name, old, new = change
    data = json.loads(instance.snapshot)
    if kind == "price":
        data["feeds"][name]["fields"]["purchase_cost"] = new
    if kind in ("lower", "upper"):
        data["bounds"][name][kind == "upper"] = new
    problem = Instance(instance.identifier, json.dumps(data).encode()).prepare()
    if kind == "restriction":
        sign = 1 if "upper" in name or name == "fat_constraint" else -1
        for rule in problem.rules:
            fun = rule["fun"]
            if fun.__name__ == name:
                def adjusted(x, config, original=fun):
                    return original(x, config) + sign * (new - old)
                adjusted.__name__ = name
                rule["fun"] = adjusted
    return problem


def make_model(problem, change):
    model = from_rufas(problem)
    kind, name, old, new = change
    if kind == "restriction" and name in model.names:
        index = model.names.index(name)
        if index in model.percentages:
            sign = 1 if "upper" in name or name == "fat_constraint" else -1
            model.percentages[index] = model.percentages[index] + sign * (new - old)
    x0 = np.clip(model.x0, *model.bounds.T)
    return replace(model, x0=x0)


def lp_duals(model, trace):
    item = next((row for row in trace if row["phase"] == "custo" and row["highs_status"] == 0), None)
    if item is None:
        return None
    x, scales = item["x"], item["scale_x"]
    a, j, div, _, missing, _ = linearize(model, x, model.residuals(x), model.residuals, scales)
    c, lp = subproblem(model, x, a, j, div, item["radius"], scales, False, missing)
    solved = linprog(c, method=LP_METHOD, options=LP_OPTIONS, **lp)
    if not solved.success:
        return None
    sensitivity = []
    for index, marginal in enumerate(solved.ineqlin.marginals):
        for step in (-1e-6, 1e-6):
            rhs = lp["b_ub"].copy()
            rhs[index] += step
            perturbed = linprog(c, method=LP_METHOD, options=LP_OPTIONS, **(lp | {"b_ub": rhs}))
            sensitivity.append({"row": index, "step_in_scaled_rhs": step, "prediction": marginal * step,
                                "observed": perturbed.fun - solved.fun if perturbed.success else None})
    bound_checks = []
    for index, (lower, upper) in enumerate(lp["bounds"]):
        for side, step, slope in ((0, -1e-6, solved.lower.marginals[index]),
                                  (1, 1e-6, solved.upper.marginals[index])):
            bounds = list(lp["bounds"])
            interval = [lower, upper]
            interval[side] += step
            bounds[index] = interval
            changed = linprog(c, method=LP_METHOD, options=LP_OPTIONS, **(lp | {"bounds": bounds}))
            bound_checks.append({"column": index, "side": side, "step": step, "prediction": step * slope,
                                 "observed": changed.fun - solved.fun if changed.success else None})
    return {"iteration": item["iteration"], "matrix": lp, "objective": c, "solution": solved.x,
            "row_marginals": solved.ineqlin.marginals, "row_slacks": solved.ineqlin.residual,
            "row_names": [*model.names, *(["dmi_safeguard"] if model.dmi_floor > 0 else [])],
            "lower_marginals": solved.lower.marginals, "upper_marginals": solved.upper.marginals,
            "reduced_costs": c - lp["A_ub"].T @ solved.ineqlin.marginals,
            "rhs_checks": sensitivity, "bound_checks": bound_checks}


def solve_case(instance, change, baseline=False):
    problem = changed_problem(instance, change)
    if np.any(problem.bounds[:, 0] > problem.bounds[:, 1]):
        return {method: {"status": "inviavel_caixa", "converged": False} for method in METHODS}
    model = make_model(problem, change)
    rows = {}
    for method in METHODS:
        start = perf_counter()
        multipliers = None
        try:
            if method == "HiGHS-SLP":
                solution = optimize(model)
                x, status = solution["x"], solution["termination"]
                converged = status == "convergente_viavel"
            else:
                options = ({"bounds": problem.bounds, "constraints": problem.rules} if method == "SLSQP"
                           else {"bounds": Bounds(*problem.bounds.T), "constraints": [problem.trust_constraint()],
                                 "jac": lambda _: model.prices, "hess": lambda _: np.zeros((len(model.x0),) * 2),
                                 "options": TRUST_OPTIONS})
                result = minimize(problem.objective, model.x0.copy(), method=method, **options)
                x, status, converged = result.x, str(result.status), bool(result.success)
                multipliers = result.get("multipliers") if method == "SLSQP" else result.get("v")
            elapsed = perf_counter() - start
            raw = validate(problem, x)
            rounded = validate(problem, list(native_round(problem, x).values()))
        except (ArithmeticError, ValueError) as exc:
            rows[method] = {"status": "falha_numerica", "converged": False, "detail": str(exc),
                            "seconds": perf_counter() - start}
            continue
        rows[method] = {"raw": raw, "rounded": rounded, "status": status, "converged": converged,
                        "seconds": elapsed, "multipliers": multipliers,
                        "active": [r["name"] for r in raw["residuals"]
                                   if r["residual"] is not None and abs(r["residual"]) <= r["tolerance"]]}
        if baseline and method == "HiGHS-SLP":
            rows[method]["duals"] = lp_duals(model, solution["trace"])
    return rows


def inventory_scenarios(job, base):
    result = []
    state = job["stock"]
    for ingredient in job["attempt"]["instance"]["feeds"]:
        key = str(ingredient["fields"]["rufas_id"])
        old = sum(source.get(key, 0) for source in state["initial"].values())
        for pct in STOCK:
            modified = json.loads(json.dumps(state))
            for origin in modified["initial"]:
                modified["initial"][origin][key] *= 1 + pct / 100
                if key in modified["lots"][origin]:
                    modified["lots"][origin][key] = [x * (1 + pct / 100) for x in modified["lots"][origin][key]]
            for method, row in base.items():
                if "rounded" not in row:
                    continue
                ration = {entry["id"]: entry["kg_ms"] for entry in row["rounded"]["ingredients"]}
                result.append({"ingredient": key, "percent": pct, "method": method, "old_kg_ms": old,
                               "new_kg_ms": old * (1 + pct / 100), "math_viable": row["rounded"]["feasible"],
                               "replay": stock_for(modified, job["group"], ration)})
    return result


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    pairs = cases()
    manifest = {"cases": {instance.identifier: instance.sha256 for instance, _ in pairs},
                "code": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in
                         [Path(__file__), *Path("po_rufas_v2").glob("*.py")]},
                "price": PRICE, "limit": LIMIT, "stock": STOCK}
    manifest = json.loads(json.dumps(manifest))
    path = out / "manifesto.json"
    if path.exists() and load(path) != manifest:
        raise ValueError("Checkpoint incompatível.")
    atomic(path, manifest)
    table, stock = [], []
    for instance, job in pairs:
        specs = [("baseline", "base", 0, 0, 0)]
        init = instance.prepare()
        for kind, name, old, levels in parameters(init):
            specs.extend((kind, name, old, old * (1 + pct / 100), pct) for pct in levels)
        for index, (kind, name, old, new, pct) in enumerate(specs):
            path = out / f"{instance.identifier}-{index:03d}.json"
            if not path.exists():
                with warnings.catch_warnings(record=True) as captured:
                    warnings.simplefilter("always")
                    results = solve_case(instance, (kind, name, old, new), index == 0)
                atomic(path, {"methods": results, "kind": kind, "parameter": name, "old": old, "new": new,
                              "percent": pct, "warning_messages": sorted({str(w.message) for w in captured})})
            case = load(path)
            results = case["methods"]
            if index == 0:
                base = results
                if job:
                    stock.extend(inventory_scenarios(job, base))
            label = f"ID {init.config.feeds_used[name].rufas_id}" if isinstance(name, int) else name
            for method, result in results.items():
                raw, rounded = result.get("raw", {}), result.get("rounded", {})
                ref = base[method].get("raw", {})
                cost, original = raw.get("independent_cost"), ref.get("independent_cost")
                delta = cost - original if raw.get("feasible") and ref.get("feasible") else None
                table.append({"instance": instance.identifier, "standard": init.data["standard"], "scenario": path.name,
                              "kind": kind, "parameter": label, "original": old, "modified": new, "percent": pct,
                              "method": method, "raw_cost_usd_animal_day": cost,
                              "rounded_cost_usd_animal_day": rounded.get("independent_cost"),
                              "delta_usd_animal_day": delta, "delta_percent": 100 * delta / original if delta is not None and original else None,
                              "raw_feasible": raw.get("feasible", False), "rounded_feasible": rounded.get("feasible", False),
                              "official": rounded.get("nutrition_at_pen_means", {}).get("approved"),
                              "converged": result["converged"], "status": result["status"], "seconds": result.get("seconds")})
            print(f"{path.stem} | {label} | {pct:+}% | " + " · ".join(
                f"{r['method']} {r['raw_cost_usd_animal_day']} USD/animal/dia (viável={r['raw_feasible']})"
                for r in table[-3:]), flush=True)
    write_csv(out / "comparacao.csv", table)
    atomic(out / "estoque.json", stock)
    write_csv(out / "estoque.csv", [{k: v for k, v in row.items() if k != "replay"} | {
        "stock_feasible": (row["replay"] or {}).get("feasible"),
        "purchase_usd": (row["replay"] or {}).get("purchase_usd")} for row in stock])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=OUT)
    run(parser.parse_args().saida)
