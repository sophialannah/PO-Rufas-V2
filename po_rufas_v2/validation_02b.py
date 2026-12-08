"""Build the expanded corpus and compare methods without changing the simulator."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import sys

from dataclasses import asdict
import numpy as np
import scipy

from .__main__ import comparison, measured, timings
from .applied import native_round, replay_nutrition
from .experiment import (
    AUDIT, COST_TOLERANCE, INSTANCES, METHODS, TOLERANCE, TRUST_OPTIONS, Instance,
    calcium_box_certificate, segment_diagnostics, validate,
)
from docs.reconstrucao_v2.etapa01b.auditar import write_json
from RUFAS.biophysical.animal.nutrients.nutrition_supply_calculator import NutritionSupplyCalculator
from RUFAS.biophysical.animal.ration.ration_optimizer import RationOptimizer


DEFAULT = Path("docs/reconstrucao_v2/etapa02b")


def problem_key(data):
    payload = {key: value for key, value in data.items() if key != "x0"}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def verify_replay(run, captured):
    observed, expected = run["result"], captured["result"]
    for field in ("status", "success", "nit", "nfev"):
        if observed.get(field) != expected.get(field):
            raise RuntimeError(f"Replay SLSQP divergente: {field}, {observed.get(field)} != {expected.get(field)}")
    np.testing.assert_allclose(observed["x"], expected["x"], rtol=0, atol=TOLERANCE["kg MS"])
    np.testing.assert_allclose(observed["fun"], expected["fun"], rtol=0, atol=COST_TOLERANCE)


def diet_report(instance, ration, group):
    problem = instance.prepare()
    ids = [feed.rufas_id for feed in problem.config.feeds_used]
    if set(ration) - set(ids):
        raise ValueError("A dieta aplicada contém alimentos fora do problema congelado.")
    quantities = [ration.get(feed_id, 0) for feed_id in ids]
    result = validate(problem, quantities)
    application = group.get("application")
    if application:
        assert application["requirements"] == asdict(problem.config.animal_requirements)
        result["nutrition_in_native_context"] = replay_nutrition(problem, ration, application["animals"])
    else:
        result["nutrition_in_native_context"] = None
    return result


def audit_native(instance, group):
    application = group.get("application")
    diet = {int(key): value for key, value in group["applied_ration"].items()}
    result = diet_report(instance, diet, group)
    nutrition = result["nutrition_in_native_context"]
    matches = None
    replay_delta = None
    if application:
        replay_delta = {}
        for field, captured in (("supply", application["average_supply"]), ("evaluation", group["applied_evaluation"])):
            observed = nutrition[field]
            assert observed.keys() == captured.keys()
            replay_delta[field] = {
                key: observed[key] - expected for key, expected in captured.items()
                if expected is not None and observed[key] is not None
            }
            assert all((observed[key] is None) == (expected is None) for key, expected in captured.items())
        matches = (
            application["ration"] == group["applied_ration"]
            and all(abs(value) <= 1e-12 for fields in replay_delta.values() for value in fields.values())
            and nutrition["approved"] == group["approved"]
        )
        if not matches:
            raise RuntimeError(f"Reprodução da aplicação divergiu em {instance.identifier}")
    return {
        "selection": group["selection"], "ration": diet,
        "applied_this_call": application is not None, "exact_context_replay": matches,
        "native_approval": group["approved"], "assessment": result, "replay_delta": replay_delta,
    }


def benchmark(instance, group, repeats):
    original = group["attempts"][-1]
    warmup = {method: measured(instance, method) for method in METHODS}
    verify_replay(warmup["SLSQP"], original)
    samples = {method: [] for method in METHODS}
    for index in range(repeats):
        for method in METHODS if index % 2 == 0 else reversed(METHODS):
            run = measured(instance, method)
            if method == "SLSQP":
                verify_replay(run, original)
            samples[method].append(run)
    native = audit_native(instance, group)
    methods = {}
    for method, runs in samples.items():
        first = runs[0]
        ration = native_round(instance.prepare(), first["result"]["x"])
        assessment = diet_report(instance, ration, group) if first["rounded"]["feasible"] else None
        methods[method] = {
            "samples": runs, "timings": timings(runs),
            "candidate_nutrition": assessment and assessment["nutrition_in_native_context"],
        }
    return {
        "id": instance.identifier, "date": group["date"], "day": group["day"], "pen": group["pen"],
        "animals": group["animals"], "category": original["instance"]["category"],
        "standard": original["instance"]["standard"], "instance_sha256": instance.sha256,
        "native_attempt": len(group["attempts"]), "native": native, "methods": methods,
        "comparison": comparison(samples),
        "calcium_certificate": calcium_box_certificate(instance.prepare()),
    }


def certify_calcium(instance):
    problem = instance.prepare()
    x = problem.bounds[:, 1]
    report = validate(problem, x)
    chunks = []
    for index, (feed, upper) in enumerate(zip(problem.config.feeds_used, x)):
        vector = np.zeros_like(x)
        vector[index] = upper
        portion = RationOptimizer.convert_decision_vec_to_feeds(problem.config, vector)
        calcium = NutritionSupplyCalculator.calculate_calcium_supply(portion)
        chunks.append({
            "id": feed.rufas_id, "upper_kg_ms": upper, "calcium_percent": feed.calcium,
            "type": feed.feed_type.name, "max_contribution_g": calcium,
            "absorption": calcium / (10 * feed.calcium * upper) if feed.calcium * upper > 0 else None,
        })
    return {
        "requirement_g": problem.config.animal_requirements.calcium,
        "contributions": chunks, "upper_bound_g": sum(row["max_contribution_g"] for row in chunks),
        "dmi_at_upper_corner": float(sum(x)), "upper_corner": report,
        **calcium_box_certificate(problem),
    }


def reference_audit(base):
    group = next(
        group for group in json.loads((base / "cenarios/nrc-automatico/captura/telemetria.json").read_text())
        if group["date"] == "2013-01-01" and group["pen"] == 3
    )
    raw = group["attempts"][-1]
    instance = Instance("nrc-automatico-dia0", json.dumps(raw["instance"]).encode())
    verify_replay(measured(instance, "SLSQP"), raw)
    problem = instance.prepare()
    built = native_round(problem, raw["result"]["x"])
    native = audit_native(instance, group)
    assert built == native["ration"]
    bruto = validate(problem, raw["result"]["x"])
    rounded = diet_report(instance, built, group)
    dmi_limit = next(row["residual"] for row in bruto["residuals"] if row["name"] == "DMI_constraint_upper")
    dmi_limit += sum(raw["result"]["x"])
    write_json(base / "referencia-aplicada.json", {
        "group": group, "raw": bruto, "rounded": rounded, "constructed": built, "native": native,
        "dmi_limit_kg_ms": dmi_limit,
        "raw_vector": raw["result"]["x"], "dmi_raw_kg_ms": sum(raw["result"]["x"]),
        "dmi_applied_kg_ms": sum(built.values()),
    })
    write_json(base / "calcio-certificado.json", certify_calcium(Instance.load("nrc")))
    first = measured(instance, "SLSQP")
    second = measured(instance, "trust-constr")
    write_json(base / "sensibilidade-tdn.json", {
        "slsqp_from_trust": measured(instance, "SLSQP", second["result"]["x"]),
        "trust_from_slsqp": measured(instance, "trust-constr", first["result"]["x"]),
        "segment": segment_diagnostics(instance, second["result"]["x"], first["result"]["x"]),
    })


def summarize(base, records):
    rows = []
    for record in records:
        for method, method_results in record["methods"].items():
            run = method_results["samples"][0]
            native = record["native"]
            candidate_nutrition = method_results["candidate_nutrition"]
            rows.append({
                **{key: record[key] for key in ("id", "category", "standard", "date", "pen", "animals")},
                "method": method, "converged": run["result"]["success"],
                "status": run["result"]["status"], "iterations": run["result"].get("nit"),
                "raw_feasible": run["raw"]["feasible"], "rounded_feasible": run["rounded"]["feasible"],
                "raw_cost": run["raw"]["independent_cost"], "rounded_cost": run["rounded"]["independent_cost"],
                "native_selection": native["selection"],
                "native_selected_cost": native["assessment"]["independent_cost"],
                "native_applied_cost": native["assessment"]["independent_cost"] if native["applied_this_call"] else None,
                "native_approved": native["native_approval"],
                "candidate_approved_in_context": candidate_nutrition["approved"] if candidate_nutrition else None,
                "certified_infeasible": record["calcium_certificate"]["certifies_infeasibility"],
                "solver_median_s": method_results["timings"]["solver"]["median"],
                "solver_iqr_s": method_results["timings"]["solver"]["iqr"],
                **{f"max_violation_{unit}": value for unit, value in run["raw"]["max_violation_by_unit"].items()},
            })
    with (base / "resumo.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=DEFAULT)
    parser.add_argument("--repeticoes", type=int, default=5)
    args = parser.parse_args()
    if args.repeticoes < 1:
        parser.error("Informe pelo menos uma repetição.")
    base = args.saida
    reference_audit(base)
    previous = {problem_key(json.loads((AUDIT / f"instancia-{name}.json").read_text())) for name in INSTANCES}
    seen = set(previous)
    directory = base / "instancias"
    directory.mkdir(exist_ok=True)
    manifest, records = [], []
    for scenario in INSTANCES:
        source = base / "cenarios" / scenario / "captura/telemetria.json"
        groups = json.loads(source.read_text(encoding="utf-8"))
        for group in groups:
            data = group["attempts"][-1]["instance"]
            fingerprint = problem_key(data)
            identifier = f"{scenario}-{group['date']}-curral{group['pen']}"
            manifest.append({
                "id": identifier, "fingerprint": fingerprint, "new": fingerprint not in seen,
                "attempts": len(group["attempts"]), "source": source.as_posix(),
            })
            if fingerprint in seen:
                continue
            seen.add(fingerprint)
            path = directory / f"{identifier}.json"
            write_json(path, data)
            record = benchmark(Instance(identifier, path.read_bytes()), group, args.repeticoes)
            records.append(record)
            write_json(base / "resultados.json", {
                "runtime": {"python": sys.version, "numpy": np.__version__, "scipy": scipy.__version__,
                            "platform": platform.platform(), "seed": 42,
                            "tolerances": TOLERANCE, "trust_options": TRUST_OPTIONS},
                "records": records,
            })
            print(identifier, "comparado", flush=True)
    write_json(base / "catalogo.json", manifest)
    summarize(base, records)


if __name__ == "__main__":
    main()
