"""Run short NRC/NASEM scenarios in isolated output directories."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


BASE = Path("docs/reconstrucao_v2/etapa01b")
PREVIOUS = BASE.parent / "referencia"
FEED = Path("input/data/feed/example_Midwest_feed.json")
LIBRARY = Path("input/data/feed/NRC_comp.csv")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path.as_posix()


def nrc_feed(folder):
    with LIBRARY.open(encoding="utf-8-sig", newline="") as stream:
        allowed = {int(row["rufas_id"]) for row in csv.DictReader(stream)}
    data = load(FEED)
    data["feeds"] = [entry for entry in data["feeds"] if entry["feed_type"] in allowed]
    for ration in data["rations"]:
        ration["feeds"] = [entry for entry in ration["feeds"] if entry["feed_type"] in allowed]
        total = sum(entry["ration_percentage"] for entry in ration["feeds"])
        if total != 100:
            for entry in ration["feeds"]:
                entry["ration_percentage"] *= 100 / total
    return save(folder / "feed.json", data)


def run(standard, traced, label, output, automatic=False, requirements=False):
    folder = BASE / label
    folder.mkdir()
    filters = output / "output_filters"
    filters.mkdir(parents=True)
    filter_source = Path("output/output_filters/_csv_all_variables.txt")
    shutil.copyfile(filter_source, filters / "csv_all_variables.txt")
    config = load(PREVIOUS / "config.json")
    config["nutrient_standard"] = standard
    metadata = load(PREVIOUS / "simulacao.json")
    metadata["files"]["config"]["path"] = save(folder / "config.json", config)
    if standard == "NRC":
        metadata["files"]["feed"]["path"] = nrc_feed(folder)
    if automatic:
        animal = load(Path(metadata["files"]["animal"]["path"]))
        animal["ration"]["user_input"] = False
        metadata["files"]["animal"]["path"] = save(folder / "animal.json", animal)
    tasks = load(PREVIOUS / "tarefas.json")
    tasks["parallel_workers"] = 1
    task = tasks["tasks"][0]
    task["metadata_file_path"] = save(folder / "simulacao.json", metadata)
    for key, name in (
        ("filters_directory", "output_filters"), ("csv_output_directory", "csv"),
        ("json_output_directory", "json"), ("logs_directory", "logs"),
    ):
        task[key] = (output / name).as_posix()
    manager = load(PREVIOUS / "gerenciador.json")
    manager["files"]["tasks"]["path"] = save(folder / "tarefas.json", tasks)
    manager_path = save(folder / "gerenciador.json", manager)
    inputs = {
        Path(entry["path"]) for entry in metadata["files"].values()
        if "path" in entry and Path(entry["path"]).is_file()
    }
    inputs.update(map(Path, task["cross_validation_file_paths"]))
    inputs.update((FEED, LIBRARY, filter_source))
    inputs.update(Path("RUFAS/input/metadata/properties").glob("*.json"))
    save(folder / "entradas.json", {
        path.as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(inputs)
    })
    launcher = ["main.py"]
    if traced:
        launcher = [str(BASE / "auditar.py"), "capturar"]
        if requirements:
            launcher.extend(["--exigencias", str(folder / "exigencias.json")])
        launcher.append(str(folder / "telemetria.json"))
    command = [
        sys.executable, "-X", "utf8", *launcher, "-p", manager_path,
        "-o", str(output), "-l", str(output / "logs"), "-g", "-v", "errors",
    ]
    with (folder / "execucao.log").open("w", encoding="utf-8") as log:
        print(subprocess.list2cmdline(command), file=log, flush=True)
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
        print(f"exit={result.returncode}", file=log)
    result.check_returncode()
    reports = list((output / "csv").glob("*.csv"))
    if len(reports) != 1:
        raise RuntimeError(f"{label}: expected one scientific report, got {len(reports)}")
    shutil.copyfile(reports[0], folder / "saida.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sufixo", default="", help="Suffix for new artifact folders.")
    parser.add_argument("--padrao", choices=("NRC", "NASEM"))
    parser.add_argument("--automatica", action="store_true", help="Use native automatic formulation.")
    parser.add_argument("--exigencias", action="store_true", help="Record requirement examples in the traced run.")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="rufas-audit-") as tmp:
        for standard in ([args.padrao] if args.padrao else ["NRC", "NASEM"]):
            for traced in (False, True):
                label = standard.lower() + ("-captura" if traced else "-controle") + args.sufixo
                run(standard, traced, label, Path(tmp) / label, args.automatica, args.exigencias)


if __name__ == "__main__":
    main()
