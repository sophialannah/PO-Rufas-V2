"""Gated full-farm observer run with a short supported ration interval."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from RUFAS.simulation_engine import SimulationEngine

from docs.reconstrucao_v2.etapa01b.referencias import save
from docs.reconstrucao_v2.etapa04.capturar import compare_reports, observe_native
from po_rufas_v2.etapa03 import load, write_csv
from po_rufas_v2.etapa04 import atomic, verify_transaction
from po_rufas_v2.etapa05a import dispatch
from po_rufas_v2.validation_02b import problem_key


BASE = Path("docs/reconstrucao_v2/etapa05b")
MODULE = "docs.reconstrucao_v2.etapa05b.dinamica"
CONFIG = Path("input/data/config/example_freestall_config.json")
META = Path("input/metadata/example_freestall_dairy_metadata.json")
TASKS = Path("input/data/tasks/example_freestall_task.json")
MANAGER = Path("input/task_manager_metadata.json")
FILTER = Path("output/output_filters/_csv_all_variables.txt")
INTERVAL = 3
NATIVE_TIMEOUT = 180


def manifest(days):
    metadata = load(META)
    inputs = [CONFIG, META, TASKS, MANAGER, FILTER, Path(__file__),
              *Path("po_rufas_v2").glob("*.py"),
              *(Path(item["path"]) for item in metadata["files"].values() if "path" in item),
              *Path("docs/reconstrucao_v2/etapa04").glob("*.py"),
              *Path("docs/reconstrucao_v2/etapa02b").glob("*.py"),
              *Path("docs/reconstrucao_v2/etapa01b").glob("*.py")]
    return {"days": days, "interval": INTERVAL, "python": sys.version, "native_timeout": NATIVE_TIMEOUT,
            "head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs if p.is_file()}}


def capture_with_inventory(path):
    original = SimulationEngine._formulate_ration
    formulations = []

    def wrap(engine):
        manager = engine.feed_manager
        ids = [feed.rufas_id for feed in manager._available_feeds]
        before = manager._query_available_feed_totals(ids)
        result = original(engine)
        formulations.append({"day": engine.time.simulation_day, "date": engine.time.current_date.date().isoformat(),
                             "before_kg_ms": before, "after_kg_ms": manager._query_available_feed_totals(ids),
                             "advance_allowance": dict(manager.advance_purchase_allowance.allowances)})
        return result

    wrap.__name__ = original.__name__
    with patch.object(SimulationEngine, "_formulate_ration", wrap):
        observe_native(path)
    atomic(path.with_name("estoque-formulacao.json"), formulations)


def native_run(folder, days, observed=False):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "concluido.json").exists():
        return
    with TemporaryDirectory(prefix="rufas-05b-") as tmp:
        output = Path(tmp)
        filters = output / "filters"
        filters.mkdir()
        shutil.copyfile(FILTER, filters / "csv_all_variables.txt")
        config = load(CONFIG)
        config["end_date"] = f"2013:{days}"
        metadata = load(META)
        animal = load(Path(metadata["files"]["animal"]["path"]))
        animal["ration"]["formulation_interval"] = INTERVAL
        metadata["files"]["config"]["path"] = save(folder / "config.json", config)
        metadata["files"]["animal"]["path"] = save(folder / "animal.json", animal)
        tasks = load(TASKS)
        tasks["parallel_workers"] = 1
        tasks["tasks"][0].update(metadata_file_path=save(folder / "simulacao.json", metadata),
                                  filters_directory=str(filters), csv_output_directory=str(output / "csv"),
                                  logs_directory=str(output / "logs"), json_output_directory=str(output / "json"))
        manager = load(MANAGER)
        manager["files"]["tasks"]["path"] = save(folder / "tarefas.json", tasks)
        launcher = ["main.py"] if not observed else ["-m", MODULE, "capturar", str(folder / "estado.json"), "--"]
        command = [sys.executable, "-X", "utf8", *launcher, "-p", save(folder / "gerenciador.json", manager),
                   "-o", str(output), "-l", str(output / "logs"), "-g", "-v", "errors"]
        with (folder / "execucao.log").open("w", encoding="utf-8") as log:
            print(subprocess.list2cmdline(command), file=log, flush=True)
            subprocess.run(command, check=True, stdout=log, stderr=subprocess.STDOUT, timeout=NATIVE_TIMEOUT,
                           env=os.environ | {"PYTHONHASHSEED": "0"})
        report, = (output / "csv").glob("*.csv")
        shutil.copyfile(report, folder / "saida.csv")
    atomic(folder / "concluido.json", {"days": days, "observed": observed})


def audit_stock(capture, csv_path):
    transactions = capture["transactions"]
    rows = [verify_transaction(state) for state in transactions]
    start = capture["movements"][0]["initial"]
    end = transactions[-1]["final"]
    prices = transactions[0]["prices"]
    ledger = {}
    for key, initial in start.items():
        changes = Counter()
        for event in capture["movements"]:
            changes[event["event"]] += event["delta"][key]
        fed = math.fsum(origin.get(int(key), 0) for row in rows for origin in row["fed"].values())
        final = math.fsum(source[key] for source in end.values())
        residual = final - (initial + math.fsum(changes.values()) - fed)
        if abs(residual) >= 1e-8:
            raise ValueError(f"Balanço inconsistente para {key}: {residual} kg MS")
        ledger[key] = {"initial_kg_ms": initial, "movements_kg_ms": dict(changes), "fed_kg_ms": fed,
                       "final_kg_ms": final, "residual_kg_ms": residual, "price_usd_kg_ms": prices[key],
                       "purchase_usd": changes["purchase_feed"] * prices[key]}
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        headers = [name for name in reader.fieldnames if name.startswith("FeedManager.")]
        values = list(reader)
    if not headers:
        raise ValueError("O controle não produziu indicadores do FeedManager.")
    for key, item in ledger.items():
        native_purchase = math.fsum(float(value) for row in values for name in headers
                                    if name.startswith("FeedManager.purchase_feed.") and f"_{key}_cost (" in name
                                    and (value := row[name]) not in ("", "None"))
        if not math.isclose(native_purchase, item["purchase_usd"], abs_tol=1e-8):
            raise ValueError(f"Custo de compra divergente para {key}: {native_purchase}")
    return {"ledger": ledger, "transactions": rows, "native_stock_columns": len(headers)}


def math_signature(snapshot):
    return hashlib.sha256(problem_key(snapshot).encode()).hexdigest()


def flatten(report, signature, duplicate):
    native, high = report["native"], report["highs"]
    repair = high["repair"] or {}
    after = repair.get("after")
    diagnostic = repair.get("diagnostic", high["diagnostic"])
    applied = native["processed"]
    final = after or high["rounded"]
    return {"id": report["id"], "signature": signature, "duplicate_in_window": duplicate, "date": report["date"],
            "pen": report["pen"], "category": report["category"], "animals": report["animals"], "standard": report["standard"],
            "native_selection": report["applied_native"]["selection"],
            "native_applied_usd_animal_day": report["applied_native"]["usd_animal_day"],
            "slsqp_raw_usd_animal_day": native["raw"]["independent_cost"],
            "slsqp_processed_usd_animal_day": applied["independent_cost"],
            "slsqp_processed_usd_pen_day": applied["independent_cost"] * report["animals"],
            "highs_raw_usd_animal_day": high["raw"]["independent_cost"],
            "highs_processed_usd_animal_day": high["rounded"]["independent_cost"],
            "highs_repaired_usd_animal_day": after["independent_cost"] if after else None,
            "highs_hypothetical_usd_pen_day": final["independent_cost"] * report["animals"],
            "highs_raw_viable": high["raw"]["feasible"], "highs_processed_viable": high["rounded"]["feasible"],
            "highs_final_viable": final["feasible"], "highs_repaired": bool(after),
            "native_converged": native["result"]["success"], "highs_status": high["slp"]["termination"],
            "native_official": report["applied_native"]["official"],
            "highs_official": diagnostic["opinion"]["approved"] if diagnostic["opinion"] else None,
            "highs_stock": diagnostic["stock"]["feasible"] if diagnostic["stock"] is not None else None,
            "highs_strict": high["policy"]["C"]["accept_candidate"], "native_seconds": native["seconds"],
            "highs_seconds": high["time"]["solver"],
            **{f"{kind}_delta_usd_animal_day": (data or {}).get("delta_usd_animal_day")
               for kind, data in report["comparable"].items()}}


def protocol(folder, days):
    folder.mkdir(parents=True, exist_ok=True)
    checkpoint = folder / "manifesto.json"
    expected = manifest(days)
    if checkpoint.exists() and load(checkpoint) != expected:
        raise ValueError("Checkpoint incompatível.")
    atomic(checkpoint, expected)
    native_run(folder / "controle", days)
    native_run(folder / "captura", days, observed=True)
    equality = compare_reports(folder)
    capture = load(folder / "captura/estado.json")
    if len(capture["transactions"]) != days:
        raise ValueError("A série de transações observada está incompleta.")
    stock = audit_stock(capture, folder / "controle/saida.csv")
    atomic(folder / "estoque.json", stock)
    atomic(folder / "equivalencia.json", equality)
    print(f"{days} dias | {equality['rows']} linhas científicas equivalentes | "
          f"{stock['native_stock_columns']} colunas FeedManager", flush=True)
    rows = []
    signatures = set()
    for i, group in enumerate(capture["groups"]):
        state = next(s for s in capture["transactions"] if s["day"] == group["day"])
        for j, attempt in enumerate(group["attempts"]):
            identifier = f"grupo-{i:03d}-tentativa-{j:02d}"
            signature = math_signature(attempt["instance"])
            duplicate = signature in signatures
            signatures.add(signature)
            job = folder / f"{identifier}-entrada.json"
            result = folder / f"{identifier}-resultado.json"
            if not result.exists():
                atomic(job, {"id": identifier, "group": group, "attempt": attempt, "stock": state})
                if len(rows) < 100:
                    dispatch(job, result)
                else:
                    atomic(result, {"error": "attempt_limit"})
            report = load(result)
            row = ({"id": identifier, "signature": signature, "error": report["error"]} if "error" in report
                   else flatten(report, signature, duplicate))
            rows.append(row)
            print(f"{identifier} | {row.get('date')} | nativa aplicada {row.get('native_applied_usd_animal_day')} "
                  f"| HiGHS hipotético {row.get('highs_processed_usd_animal_day')} USD/animal/dia "
                  f"| viável {row.get('highs_final_viable')} | estoque {row.get('highs_stock')} "
                  f"| parecer {row.get('highs_official')} | {row.get('highs_status', row.get('error'))}", flush=True)
    write_csv(folder / "comparacao.csv", rows)
    unique = [row for row in rows if "error" not in row and not row["duplicate_in_window"]]
    atomic(folder / "resumo.json", {"days": days, "attempts": len(rows), "distinct": len(signatures),
                                    "formulation_dates": sorted({g["date"] for g in capture["groups"]}),
                                    "rows": rows, "termination": Counter(r["highs_status"] for r in unique),
                                    "median_seconds": {key: median(r[key] for r in unique) for key in
                                                       ("native_seconds", "highs_seconds")} if unique else {}})


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "capturar":
        path = Path(sys.argv[2])
        sys.argv = [sys.argv[0], *sys.argv[4:]]
        capture_with_inventory(path)
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("controle", "protocolo", "comparar"))
    parser.add_argument("--dias", type=int, choices=(1, 7, 14, 30), default=1)
    parser.add_argument("--saida", type=Path, default=BASE / "resultados")
    args = parser.parse_args()
    args.saida = Path(os.path.relpath(args.saida))
    folder = args.saida / f"{args.dias}d"
    if args.action == "controle":
        native_run(folder / "controle", args.dias)
    elif args.action == "comparar":
        print(json.dumps(compare_reports(folder), ensure_ascii=False))
    else:
        for days in (1, 7, 14):
            if days >= args.dias:
                break
            if not (args.saida / f"{days}d/resumo.json").exists():
                raise ValueError(f"Finalize a rodada de {days} dia(s) primeiro.")
        protocol(folder, args.dias)


if __name__ == "__main__":
    main()
