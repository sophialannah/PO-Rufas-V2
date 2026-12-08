"""Run a gated NRC observer experiment with file-only worker inputs."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

from docs.reconstrucao_v2.etapa01b.referencias import save
from docs.reconstrucao_v2.etapa04.capturar import compare_reports, observe_native
from .applied import native_round
from .etapa03 import load, native_assessment, slp_run, write_csv
from .etapa04 import atomic, verify_transaction
from .etapa04b import adaptive_repair, nutrient_rows
from .experiment import Instance, validate
from .operational import daily_replay, herd_request, policies


REFERENCE = Path("docs/reconstrucao_v2/etapa01b/nrc-controle-automatico")
BASE = Path("docs/reconstrucao_v2/etapa05a")
FILTER = Path("output/output_filters/_csv_all_variables.txt")
BUDGET = {"native_seconds": 180, "worker_seconds": 30, "max_attempts": 100}


def native_run(folder, days, observed=False):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "concluido.json").exists():
        return
    with TemporaryDirectory(prefix="rufas-05a-") as temp:
        output = Path(temp)
        filters = output / "filters"
        filters.mkdir()
        shutil.copyfile(FILTER, filters / "csv_all_variables.txt")
        config = load(REFERENCE / "config.json")
        year, start = map(int, config["start_date"].split(":"))
        config["end_date"] = f"{year}:{start + days - 1}"
        metadata = load(REFERENCE / "simulacao.json")
        metadata["files"]["config"]["path"] = save(folder / "config.json", config)
        tasks = load(REFERENCE / "tarefas.json")
        tasks["parallel_workers"] = 1
        task = tasks["tasks"][0]
        task.update(metadata_file_path=save(folder / "simulacao.json", metadata),
                    filters_directory=str(filters), csv_output_directory=str(output / "csv"),
                    logs_directory=str(output / "logs"), json_output_directory=str(output / "json"))
        manager = load(REFERENCE / "gerenciador.json")
        manager["files"]["tasks"]["path"] = save(folder / "tarefas.json", tasks)
        launcher = ["main.py"] if not observed else [
            "-m", "po_rufas_v2.etapa05a", "capturar", str(folder / "estado.json"), "--"]
        command = [sys.executable, "-X", "utf8", *launcher, "-p", save(folder / "gerenciador.json", manager),
                   "-o", str(output), "-l", str(output / "logs"), "-g", "-v", "errors"]
        with (folder / "execucao.log").open("w", encoding="utf-8") as log:
            subprocess.run(command, check=True, stdout=log, stderr=subprocess.STDOUT,
                           timeout=BUDGET["native_seconds"], env=os.environ | {"PYTHONHASHSEED": "0"})
        report, = (output / "csv").glob("*.csv")
        shutil.copyfile(report, folder / "saida.csv")
    atomic(folder / "concluido.json", {"days": days, "observed": observed})


def stock_for(state, group, ration):
    if state is None or min(ration.values(), default=-1) < 0 or str(group["pen"]) not in state["pens"]:
        return None
    pen = str(group["pen"])
    pens = state["pens"] | {pen: state["pens"][pen] | {"ration": ration}}
    return daily_replay(state, herd_request(pens))


def worker(job):
    group, attempt, state = job["group"], job["attempt"], job["stock"]
    instance = Instance(job["id"], json.dumps(attempt["instance"]).encode())
    problem = instance.prepare()
    context = group.get("application", {}).get("animals")
    high = slp_run(instance)
    native = attempt["result"]
    applied = {int(key): value for key, value in group["applied_ration"].items()}

    def check(x):
        ration = native_round(problem, np.asarray(x, dtype=float))
        return inspect_ration(ration)

    def inspect_ration(ration):
        opinion = native_assessment(problem, ration, context)
        stock = stock_for(state, group, ration)
        return {"ration": ration, "opinion": opinion, "criteria": nutrient_rows(problem, opinion), "stock": stock}

    native_ration = native_round(problem, np.asarray(native["x"], dtype=float))
    native_raw = validate(problem, native["x"])
    native_processed = validate(problem, list(native_ration.values()))
    native_diagnostic = check(native["x"])
    high_diagnostic = check(high["result"]["x"])
    repair = None
    effective = high["rounded"]
    if high["raw"]["feasible"] and not effective["feasible"]:
        repair = adaptive_repair(problem, high["result"]["x"])
        if repair.get("after"):
            effective = repair["after"]
            repair["diagnostic"] = inspect_ration({r["id"]: r["kg_ms"] for r in effective["ingredients"]})
    effective_diagnostic = (repair or {}).get("diagnostic", high_diagnostic)

    def policy(converged, validation, diagnostic):
        return policies(converged, validation["feasible"],
                        diagnostic["stock"]["feasible"] if diagnostic["stock"] else None,
                        diagnostic["opinion"]["approved"] if diagnostic["opinion"] else None)

    native_policy = policy(native["success"], native_processed, native_diagnostic)
    high_policy = policy(high["result"]["success"], effective, effective_diagnostic)
    comparison = {}
    for label, left, right, allowed in (
        ("raw", native_raw, high["raw"], native_raw["feasible"] and high["raw"]["feasible"]),
        ("processed", native_processed, effective, native_policy["B"]["accept_candidate"] and high_policy["B"]["accept_candidate"]),
        ("stock", native_processed, effective, all(p["B"]["accept_candidate"] and d["stock"] is not None
                                                    and d["stock"]["feasible"] for p, d in
                                                    ((native_policy, native_diagnostic), (high_policy, effective_diagnostic)))),
        ("strict", native_processed, effective, native_policy["C"]["accept_candidate"] and high_policy["C"]["accept_candidate"]),
    ):
        a, b = left["independent_cost"], right["independent_cost"]
        comparison[label] = {"delta_usd_animal_day": b - a, "percent": (b - a) / a * 100 if a else None} if allowed else None
    return {"id": job["id"], "snapshot_sha256": instance.sha256, "date": group["date"], "pen": group["pen"],
            "animals": group["animals"], "category": attempt["instance"]["category"], "standard": attempt["instance"]["standard"],
            "native": {"result": native, "raw": native_raw, "processed": native_processed, "diagnostic": native_diagnostic,
                       "seconds": attempt["elapsed_seconds"], "policy": native_policy},
            "applied_native": inspect_ration(applied) | {"selection": group.get("selection"), "official": group.get("approved"),
                                                         "usd_animal_day": sum(
                                                             float(price) * applied.get(feed.rufas_id, 0)
                                                             for feed, price in zip(problem.config.feeds_used, problem.config.price_list))},
            "highs": high | {"diagnostic": high_diagnostic, "repair": repair, "policy": high_policy},
            "comparable": comparison}


def dispatch(job_path, target):
    try:
        subprocess.run([sys.executable, "-X", "utf8", "-m", "po_rufas_v2.etapa05a", "worker", str(job_path), str(target)],
                       check=True, timeout=BUDGET["worker_seconds"], capture_output=True, text=True, encoding="utf-8")
    except subprocess.TimeoutExpired:
        atomic(target, {"error": "timeout"})
    except subprocess.CalledProcessError as exc:
        atomic(target, {"error": "worker_failure", "stderr": exc.stderr})


def protocol(root, days):
    for earlier in (1, 3):
        if earlier >= days:
            break
        gate = root / f"{earlier}d/equivalencia.json"
        if not gate.exists() or not load(gate)["values_equal"]:
            raise ValueError(f"Equivalência de {earlier} dia(s) ainda não confirmada.")
    folder = root / f"{days}d"
    folder.mkdir(parents=True, exist_ok=True)
    metadata = load(REFERENCE / "simulacao.json")
    sources = [Path(__file__), FILTER, *REFERENCE.glob("*.json"), *Path("po_rufas_v2").glob("*.py"),
               *(Path(item["path"]) for item in metadata["files"].values() if "path" in item),
               Path("docs/reconstrucao_v2/etapa04/capturar.py"),
               Path("docs/reconstrucao_v2/etapa01b/auditar.py"),
               Path("docs/reconstrucao_v2/etapa02b/capturar.py")]
    manifest = {"budget": BUDGET, "days": days, "python": sys.version,
                "official_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                "inputs": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources if path.is_file()}}
    pointer = folder / "manifesto.json"
    if pointer.exists() and load(pointer) != manifest:
        raise ValueError("Checkpoint incompatível.")
    atomic(pointer, manifest)
    native_run(folder / "controle", days)
    native_run(folder / "captura", days, observed=True)
    equivalence = compare_reports(folder)
    capture = load(folder / "captura/estado.json")
    for state in capture["transactions"]:
        verify_transaction(state)
    atomic(folder / "equivalencia.json", equivalence)
    print(f"{days} dia(s) | {equivalence['columns']} colunas e {equivalence['rows']} linhas equivalentes", flush=True)
    rows = []
    for i, group in enumerate(capture["groups"]):
        state = next((s for s in capture["transactions"] if s["day"] == group["day"]), None)
        for j, attempt in enumerate(group["attempts"]):
            identifier = f"grupo-{i:03d}-tentativa-{j:02d}"
            job_path, target = folder / f"{identifier}-entrada.json", folder / f"{identifier}-resultado.json"
            if not target.exists():
                atomic(job_path, {"id": identifier, "group": group, "attempt": attempt, "stock": state})
                if len(rows) < BUDGET["max_attempts"]:
                    dispatch(job_path, target)
                else:
                    atomic(target, {"error": "attempt_limit"})
            report = load(target)
            if "error" in report:
                rows.append({"id": identifier, "error": report["error"]})
                print(f"{identifier} | {report['error']}", flush=True)
                continue
            native, high = report["native"], report["highs"]
            repaired = (high["repair"] or {}).get("after")
            diagnostic = (high["repair"] or {}).get("diagnostic", high["diagnostic"])
            row = {"id": identifier, "date": report["date"], "pen": report["pen"], "category": report["category"],
                   "native_applied_usd_animal_day": report["applied_native"]["usd_animal_day"],
                   "native_raw_usd_animal_day": native["raw"]["independent_cost"],
                   "native_processed_usd_animal_day": native["processed"]["independent_cost"],
                   "highs_raw_usd_animal_day": high["raw"]["independent_cost"],
                   "highs_processed_usd_animal_day": high["rounded"]["independent_cost"],
                   "highs_repaired_usd_animal_day": repaired["independent_cost"] if repaired else None,
                   "highs_raw_viable": high["raw"]["feasible"], "highs_processed_viable": high["rounded"]["feasible"],
                   "highs_repaired": bool(repaired), "highs_termination": high["slp"]["termination"],
                   "highs_stock": diagnostic["stock"]["feasible"] if diagnostic["stock"] else None,
                   "highs_approval": diagnostic["opinion"]["approved"] if diagnostic["opinion"] else None,
                   "highs_strict": high["policy"]["C"]["accept_candidate"],
                   "highs_seconds": high["time"]["solver"], "native_seconds": native["seconds"],
                   "comparable": report["comparable"]}
            rows.append(row)
            print(f"{identifier} | aplicado nativo={row['native_applied_usd_animal_day']:.9g} "
                  f"| HiGHS hipotético (processado)={row['highs_processed_usd_animal_day']:.9g} USD/animal/dia "
                  f"| viável={row['highs_processed_viable']} reparado={row['highs_repaired']} "
                  f"| parecer={row['highs_approval']}", flush=True)
    write_csv(folder / "comparacao.csv", rows)
    atomic(folder / "resumo.json", {"days": days, "groups": len(capture["groups"]), "rows": rows})


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "capturar":
        path = Path(sys.argv[2])
        sys.argv = [sys.argv[0], *sys.argv[4:]]
        observe_native(path)
        return
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        atomic(Path(sys.argv[3]), worker(load(Path(sys.argv[2]))))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("controle", "protocolo", "comparar"))
    parser.add_argument("--dias", type=int, choices=(1, 3, 7), default=1)
    parser.add_argument("--saida", type=Path, default=BASE / "evidencias")
    args = parser.parse_args()
    if args.acao == "controle":
        native_run(args.saida / f"{args.dias}d/controle", args.dias)
    elif args.acao == "comparar":
        print(json.dumps(compare_reports(args.saida / f"{args.dias}d"), ensure_ascii=False))
    else:
        protocol(args.saida, args.dias)


if __name__ == "__main__":
    main()
