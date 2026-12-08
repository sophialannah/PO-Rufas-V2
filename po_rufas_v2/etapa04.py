"""Operational evidence, post-rounding repair, and isolated stock comparison."""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

from docs.reconstrucao_v2.etapa01b.auditar import write_json
from .applied import replay_nutrition
from .etapa03 import METHODS, SLP, corpus, load, solve_case, write_csv
from .experiment import Instance, validate
from .operational import daily_replay, herd_request, nutrition_reasons, policies, repair
from .slp import box_certificate, from_rufas
from .validation_02b import problem_key


BASE = Path("docs/reconstrucao_v2/etapa04")
STAGE03 = BASE.parent / "etapa03/experimento"


def atomic(path, payload):
    temporary = path.with_suffix(".tmp")
    write_json(temporary, payload)
    temporary.replace(path)


def verify_transaction(state):
    demand = herd_request(state["pens"])
    assert demand == {int(key): value for key, value in state["demand"].items()}
    replay = daily_replay(state, demand)
    assert replay["feasible"] == state["fulfilled"]
    for key, value in state["purchases"].items():
        assert math.isclose(replay["purchases"][int(key)], value, abs_tol=1e-8)
    for kind in ("farmgrown", "purchased"):
        for key, value in state["final"][kind].items():
            assert math.isclose(replay["final"][kind][int(key)], value, abs_tol=1e-8)
        for key, value in state["deducted"][kind].items():
            assert math.isclose(replay["fed"][kind][int(key)], value, abs_tol=1e-8)
    return replay


def operational_case(case, group, state):
    records = []
    for method in METHODS:
        result = case["methods"][method]
        processed = {row["id"]: row["kg_ms"] for row in result["rounded"]["ingredients"]}
        stock = None
        animals = state["pens"][str(group["pen"])]["animals"]
        if min(processed.values()) >= 0:
            pens = {**state["pens"], str(group["pen"]): {"animals": animals, "ration": processed}}
            stock = daily_replay(state, herd_request(pens))
        nutrition = result["native_nutrition"]
        approval = nutrition["approved"] if nutrition else None
        operational = stock["feasible"] if stock else None
        repaired = None
        if result["raw"]["feasible"] and not result["rounded"]["feasible"]:
            problem = Instance(case["instance"], json.dumps(group["attempts"][-1]["instance"]).encode()).prepare()
            repaired = repair(problem, result["result"]["x"])
            if repaired["after"]:
                ration = {row["id"]: row["kg_ms"] for row in repaired["after"]["ingredients"]}
                pens = {**state["pens"], str(group["pen"]): {"animals": animals, "ration": ration}}
                repaired_stock = daily_replay(state, herd_request(pens))
                context = group.get("application", {}).get("animals")
                opinion = replay_nutrition(problem, ration, context) if context else None
                repaired.update(inventory=repaired_stock, native_nutrition=opinion,
                                policy=policies(result["result"]["success"], True, repaired_stock["feasible"],
                                                opinion["approved"] if opinion else None))
        records.append({
            "instance": case["instance"], "method": method, "animals_at_request": animals,
            "raw_cost_usd_animal_day": result["raw"]["independent_cost"],
            "processed_cost_usd_animal_day": result["rounded"]["independent_cost"],
            "processed_cost_usd_pen_day": result["rounded"]["independent_cost"] * animals,
            "raw_feasible": result["raw"]["feasible"], "rounded_feasible": result["rounded"]["feasible"],
            "converged": result["result"]["success"], "status": result["result"]["status"],
            "solver_seconds": result["timing_summary"]["solver"]["median"],
            "approval": approval, "nutrition_reasons": nutrition_reasons(nutrition, case["category"]),
            "operational": operational, "inventory": stock,
            "repair": repaired,
            "policy": policies(result["result"]["success"], result["rounded"]["feasible"], operational, approval),
        })
    return records


def audit_history(out):
    snapshots, contexts = corpus()
    repairs, diagnoses, certificates = [], [], []
    for name, instance in snapshots.items():
        problem = instance.prepare()
        case = load(STAGE03 / f"{name}.json")
        animal_state = contexts[problem_key(json.loads(instance.snapshot))].get("application", {}).get("animals")
        for method, result in case["methods"].items():
            raw, rounded = result["raw"], result["rounded"]
            lost = raw["feasible"] and not rounded["feasible"]
            reasons = nutrition_reasons(result["native_nutrition"], case["category"])
            representative = rounded["nutrition_at_pen_means"]["approved"]
            diagnoses.append({
                "instance": name, "method": method, "math_raw": raw["feasible"], "math_processed": rounded["feasible"],
                "nutrition_available": reasons is not None, "nutrition_reasons": reasons,
                "nutrition_approved": None if reasons is None else not reasons,
                "context": "individual_frozen" if reasons is not None else "unavailable",
                "introduced_by_rounding": lost,
                "representative_approval": representative,
                "approval_differs_from_representative": (
                    None if reasons is None or representative is None else representative != (not reasons)
                ),
                "solver_evaluator_disagree": rounded["feasible"] and bool(reasons),
                "context_changed_in_comparison": False,
                "policy": policies(result["result"]["success"], rounded["feasible"], None,
                                   None if reasons is None else not reasons),
            })
            if lost:
                projected = repair(problem, result["result"]["x"])
                violations = [row for row in rounded["residuals"]
                              if row["violation"] is None or row["violation"] > row["tolerance"]]
                for row in violations:
                    denominator = {
                        "DMI_constraint_upper": problem.config.initial_dry_matter_requirement
                        * (1 + problem.config.dmi_constraint_fraction),
                        "protein_constraint_lower": problem.config.animal_requirements.metabolizable_protein,
                    }.get(row["name"])
                    row["relative_to_limit"] = row["violation"] / abs(denominator) if denominator and row["violation"] is not None else None
                if projected["after"] and animal_state:
                    repaired = {row["id"]: row["kg_ms"] for row in projected["after"]["ingredients"]}
                    projected["native_nutrition"] = replay_nutrition(problem, repaired, animal_state)
                repairs.append({
                    "instance": name, "method": method, "raw": raw, "processed": rounded,
                    "violations": violations, "repair": projected,
                })
        recorded = case["methods"][SLP]["slp"]["certificate"]
        if recorded:
            model = from_rufas(problem)
            independently = box_certificate(model)
            assert recorded == independently
            row, offset = model.affine[model.names.index(recorded["row"])]
            corner = np.where(row >= 0, model.bounds[:, 1], model.bounds[:, 0])
            direct = problem.original_residuals(corner)[model.names.index(recorded["row"])]
            assert abs(direct - recorded["upper"]) <= 1e-8
            certificates.append({"instance": name, **recorded, "coefficients": row,
                                 "constant": offset, "bounds": model.bounds, "max_corner": corner,
                                 "original_callback_at_max": direct})
    atomic(out / "arredondamento.json", repairs)
    atomic(out / "pareceres.json", diagnoses)
    atomic(out / "certificados.json", certificates)
    return {"repairs": len(repairs), "repaired": sum(row["repair"]["status"] == "repaired" for row in repairs),
            "certificates": len(certificates),
            "reasons": dict(Counter(reason for row in diagnoses for reason in row["nutrition_reasons"] or []))}


def synthetic():
    state = {"initial": {"farmgrown": {1: 2}, "purchased": {1: 1}},
             "lots": {"farmgrown": {1: [2]}, "purchased": {1: [1]}},
             "prices": {1: 2}, "allowances": {1: 2}}
    zero = {**state, "initial": {"farmgrown": {1: 0}, "purchased": {1: 0}},
            "lots": {"farmgrown": {}, "purchased": {}}}
    return {name: daily_replay(case, demand) for name, case, demand in (
        ("suficiente", state, {1: 2.5}), ("limite", state, {1: 5}),
        ("insuficiente", state, {1: 5.01}), ("zero_compravel", zero, {1: 1}),
        ("zero_nao_compravel", {**zero, "allowances": {1: 0}}, {1: 1}),
        ("id_indisponivel", state, {2: 1}), ("residuo_deducao", state, {1: 0.0005}),
    )}


def execute(out, capture, repeats):
    out.mkdir(parents=True, exist_ok=True)
    expected = {"capture_sha256": hashlib.sha256(capture.read_bytes()).hexdigest(), "repetitions": repeats,
                "version": sys.version, "inputs_sha256": {
                    path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in [*sorted(STAGE03.glob("*.json")), Path(__file__), Path(__file__).with_name("operational.py")]}}
    meta = out / "manifesto.json"
    if meta.exists() and load(meta) != expected:
        raise ValueError("O checkpoint pertence a outros dados ou opções.")
    atomic(meta, expected)
    history = audit_history(out)
    data = load(capture)
    stock = [verify_transaction(state) for state in data["transactions"]]
    atomic(out / "transacoes-replay.json", stock)
    atomic(out / "sinteticos.json", synthetic())
    if data["movements"] and stock:
        prior = data["movements"][0]["initial"]
        final = data["transactions"][-1]["final"]
        inventory_balance = {
            key: math.fsum(source[key] for source in final.values()) - (
                qty + math.fsum(event["delta"][key] for event in data["movements"])
                - math.fsum(source.get(int(key), 0) for row in stock for source in row["fed"].values())
            ) for key, qty in prior.items()
        }
        assert max(map(abs, inventory_balance.values())) < 1e-8
        atomic(out / "balanco-periodo.json", inventory_balance)
    rows = []
    for index, group in enumerate(data["groups"]):
        state = next(state for state in data["transactions"] if state["day"] == group["day"])
        name = f"freestall-dia{group['day']}-curral{group['pen']}-{index}"
        path = out / f"{name}.json"
        if path.exists():
            records = load(path)["operational"]
        else:
            snapshot = json.dumps(group["attempts"][-1]["instance"]).encode()
            instance = Instance(name, snapshot)
            case = solve_case(instance, group, METHODS, repeats)
            records = operational_case(case, group, state)
            atomic(path, {"model": json.loads(snapshot), "case": case, "operational": records})
        rows.extend(records)
        for row in records:
            print(f"{name} | {row['method']} | {row['processed_cost_usd_animal_day']:.9g} USD/animal/dia | "
                  f"matemática={row['rounded_feasible']} estoque={row['operational']} parecer={row['approval']} "
                  f"compra USD={row['inventory']['purchase_usd'] if row['inventory'] else None}", flush=True)
    write_csv(out / "comparacao.csv", [{key: value for key, value in row.items()
                                         if key not in ("inventory", "policy", "nutrition_reasons", "repair")}
                                       | {"repair_status": row["repair"]["status"] if row["repair"] else None,
                                          "repair_cost_usd_animal_day": row["repair"]["after"]["independent_cost"]
                                          if row["repair"] and row["repair"]["after"] else None}
                                       | {f"policy_{k}": v["accept_candidate"] for k, v in row["policy"].items()}
                                       for row in rows])
    atomic(out / "resumo.json", {"history": history, "transactions": len(stock), "evaluations": len(rows)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("comparar", "validar", "reparar", "estoque", "checkpoint"))
    parser.add_argument("--saida", type=Path, default=BASE / "resultados")
    parser.add_argument("--captura", type=Path, default=BASE / "freestall-validado/captura/estado.json")
    parser.add_argument("--repeticoes", type=int, default=1)
    parser.add_argument("--instancia", default="nrc-automatico")
    parser.add_argument("--vetor", type=json.loads)
    args = parser.parse_args()
    if args.action == "comparar":
        if args.repeticoes < 1:
            parser.error("--repeticoes deve ser positivo")
        execute(args.saida, args.captura, args.repeticoes)
    elif args.action == "estoque":
        for state in load(args.captura)["transactions"]:
            result = verify_transaction(state)
            print(f"dia {state['day']} | {sum(result['demand'].values()):.8g} kg MS solicitados | "
                  f"{result['purchase_usd']:.8g} USD compra diária | balanço conferido")
    elif args.action == "checkpoint":
        print(*(path.name for path in sorted(args.saida.glob("*.json"))), sep="\n")
    else:
        if args.vetor is None:
            parser.error("Informe --vetor")
        problem = corpus()[0][args.instancia].prepare()
        if args.action == "reparar":
            result = repair(problem, args.vetor)
            print(result["status"], result["ticks"], result["before"]["independent_cost"], "USD/animal/dia antes",
                  result["after"]["independent_cost"] if result["after"] else None, "USD/animal/dia depois")
        else:
            from .applied import native_round
            result = validate(problem, list(native_round(problem, np.asarray(args.vetor)).values()))
            print(f"viável={result['feasible']} | {result['independent_cost']:.12g} USD/animal/dia | "
                  f"violações={result['max_violation_by_unit']}")


if __name__ == "__main__":
    main()
