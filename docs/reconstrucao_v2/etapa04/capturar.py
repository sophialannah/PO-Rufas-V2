"""Execute a short official freestall scenario and observe inventory transactions."""

import argparse
from contextlib import ExitStack
import csv
import hashlib
from dataclasses import asdict
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from docs.reconstrucao_v2.etapa01b.auditar import capture, write_json
from docs.reconstrucao_v2.etapa01b.referencias import load, save
from docs.reconstrucao_v2.etapa02b.capturar import observe
from RUFAS.biophysical.animal.herd_manager import HerdManager
from RUFAS.biophysical.feed_storage.feed_manager import FeedManager
from RUFAS.main import main as native_main


def observe_native(path):
    transactions, groups, movements = [], [], []
    daily = FeedManager.manage_daily_feed_request
    requests = HerdManager.collect_daily_feed_request
    pens = {}

    def daily_request(herd):
        pens.clear()
        pens.update({pen.id: {"animals": len(pen.animals_in_pen), "ration": pen.ration.copy()}
                     for pen in herd.all_pens})
        return requests(herd)

    def observed_daily(manager, request, time):
        prices = {feed.rufas_id: feed.purchase_cost for feed in manager._available_feeds}
        ids = sorted(prices.keys() | request.requested_feed.keys())

        def inventory():
            farm = dict.fromkeys(ids, 0.0)
            for storage in manager.active_storages.values():
                if storage.rufas_feed_id in farm:
                    farm[storage.rufas_feed_id] += sum(crop.dry_matter_mass for crop in storage.stored)
            total = manager._query_available_feed_totals(ids)
            return {"farmgrown": farm, "purchased": {key: total[key] - farm[key] for key in ids}}

        before = inventory()
        farm_lots, purchased_lots = manager._gather_available_feeds_by_id()
        lots = {kind: {key: [lot.dry_matter_mass for lot in value] for key, value in source.items()}
                for kind, source in (("farmgrown", farm_lots), ("purchased", purchased_lots))}
        purchases = manager._cumulative_purchased_feeds.copy()
        result = daily(manager, request, time)
        transactions.append({
            "day": time.simulation_day, "initial": before, "final": inventory(), "prices": prices,
            "allowances": dict(manager.runtime_purchase_allowance.allowances),
            "demand": request.requested_feed.copy(), "fulfilled": result[0], "deducted": asdict(result[1]),
            "purchases": {key: manager._cumulative_purchased_feeds.get(key, 0) - purchases.get(key, 0) for key in ids},
            "pens": pens.copy(),
            "lots": lots,
        })
        return result

    observed_daily.__name__ = daily.__name__
    daily_request.__name__ = requests.__name__

    def observe_movement(original):
        def wrapped(manager, *args, **kwargs):
            ids = [feed.rufas_id for feed in manager._available_feeds]
            before = manager._query_available_feed_totals(ids)
            result = original(manager, *args, **kwargs)
            after = manager._query_available_feed_totals(ids)
            movements.append({"event": original.__name__, "initial": before, "final": after,
                              "delta": {key: after[key] - before[key] for key in ids}})
            return result
        wrapped.__name__ = original.__name__
        return wrapped

    try:
        with capture(groups), observe(groups), patch.object(FeedManager, "manage_daily_feed_request", observed_daily), patch.object(
            HerdManager, "collect_daily_feed_request", daily_request
        ), ExitStack() as events:
            for method in ("stock_initial_storage_inventory", "receive_crop", "process_degradations", "purchase_feed"):
                events.enter_context(patch.object(FeedManager, method, observe_movement(getattr(FeedManager, method))))
            native_main()
    finally:
        write_json(path, {"transactions": transactions, "groups": groups, "movements": movements})


def compare_reports(folder):
    paths = [folder / mode / "saida.csv" for mode in ("controle", "captura")]
    with paths[0].open(encoding="utf-8-sig", newline="") as left, paths[1].open(
        encoding="utf-8-sig", newline=""
    ) as right:
        control, capture_report = csv.DictReader(left), csv.DictReader(right)
        left_rows, right_rows = list(control), list(capture_report)
        assert len(control.fieldnames) == len(set(control.fieldnames))
        assert len(capture_report.fieldnames) == len(set(capture_report.fieldnames))
        assert set(control.fieldnames) == set(capture_report.fieldnames) and left_rows == right_rows
    return {"columns": len(control.fieldnames), "rows": len(left_rows), "values_equal": True,
            "columns_in_same_order": control.fieldnames == capture_report.fieldnames,
            "byte_equal": paths[0].read_bytes() == paths[1].read_bytes(),
            "sha256": {path.parent.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path)
    parser.add_argument("--observar", type=Path)
    parser.add_argument("native_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.observar:
        sys.argv = [sys.argv[0], *args.native_args[1:]]
        observe_native(args.observar)
        return
    args.saida.mkdir(parents=True)
    for mode in ("controle", "captura"):
        target = args.saida / mode
        target.mkdir()
        with TemporaryDirectory(prefix="rufas-04-") as temp:
            output = Path(temp)
            filters = output / "filters"
            filters.mkdir()
            shutil.copyfile("output/output_filters/_csv_all_variables.txt", filters / "csv_all_variables.txt")
            config = load(Path("input/data/config/example_freestall_config.json"))
            config["end_date"] = "2013:4"
            meta = load(Path("input/metadata/example_freestall_dairy_metadata.json"))
            meta["files"]["config"]["path"] = save(target / "config.json", config)
            tasks = load(Path("input/data/tasks/example_freestall_task.json"))
            tasks["parallel_workers"] = 1
            tasks["tasks"][0].update(metadata_file_path=save(target / "simulacao.json", meta),
                                      filters_directory=str(filters), csv_output_directory=str(output / "csv"),
                                      logs_directory=str(output / "logs"), json_output_directory=str(output / "json"))
            manager = load(Path("input/task_manager_metadata.json"))
            manager["files"]["tasks"]["path"] = save(target / "tarefas.json", tasks)
            launcher = ["main.py"] if mode == "controle" else [
                "-m", "docs.reconstrucao_v2.etapa04.capturar", "--observar", str(target / "estado.json"), "--"]
            command = [sys.executable, "-X", "utf8", *launcher, "-p", save(target / "gerenciador.json", manager),
                       "-o", str(output), "-l", str(output / "logs"), "-g", "-v", "errors"]
            with (target / "execucao.log").open("w", encoding="utf-8") as log:
                print(subprocess.list2cmdline(command), file=log, flush=True)
                subprocess.run(command, check=True, stdout=log, stderr=subprocess.STDOUT)
            report, = (output / "csv").glob("*.csv")
            shutil.copyfile(report, target / "saida.csv")
    write_json(args.saida / "equivalencia.json", compare_reports(args.saida))


if __name__ == "__main__":
    main()
