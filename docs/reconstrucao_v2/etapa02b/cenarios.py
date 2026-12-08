"""Reproduce the three short extended reference scenarios from the repository root."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from docs.reconstrucao_v2.etapa01b.referencias import load, save


BASE = Path("docs/reconstrucao_v2/etapa02b")
SOURCES = {"nrc-automatico": "nrc-controle-automatico", "nrc": "nrc-controle-validado",
           "nasem": "nasem-controle-validado"}


def run(scenario, captured, destination):
    source = BASE.parent / "etapa01b" / SOURCES[scenario]
    folder = destination / scenario / ("captura" if captured else "controle")
    folder.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory(prefix="rufas-02b-") as tmp:
        output = Path(tmp)
        filter_folder = output / "filtros"
        filter_folder.mkdir()
        shutil.copyfile("output/output_filters/_csv_all_variables.txt", filter_folder / "csv_all_variables.txt")
        config = load(source / "config.json")
        config["end_date"] = "2013:121"
        metadata = load(source / "simulacao.json")
        metadata["files"]["config"]["path"] = save(folder / "config.json", config)
        tasks = load(source / "tarefas.json")
        task = tasks["tasks"][0]
        task["metadata_file_path"] = save(folder / "simulacao.json", metadata)
        for key, name in (
            ("filters_directory", "filtros"), ("csv_output_directory", "csv"),
            ("json_output_directory", "json"), ("logs_directory", "logs"),
        ):
            task[key] = (output / name).as_posix()
        manager = load(source / "gerenciador.json")
        manager["files"]["tasks"]["path"] = save(folder / "tarefas.json", tasks)
        manager_path = save(folder / "gerenciador.json", manager)
        paths = [Path(entry["path"]) for entry in metadata["files"].values()
                 if "path" in entry and Path(entry["path"]).is_file()]
        paths.extend(map(Path, task["cross_validation_file_paths"]))
        save(folder / "entradas.json", {
            path.as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths
        })
        launcher = ["main.py"]
        if captured:
            launcher = ["-m", "docs.reconstrucao_v2.etapa02b.capturar", str(folder / "telemetria.json")]
        command = [sys.executable, "-X", "utf8", *launcher, "-p", manager_path,
                   "-o", str(output), "-l", str(output / "logs"), "-g", "-v", "errors"]
        with (folder / "execucao.log").open("w", encoding="utf-8") as log:
            print(subprocess.list2cmdline(command), file=log, flush=True)
            status = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
            print(f"exit={status.returncode}", file=log)
        status.check_returncode()
        report, = (output / "csv").glob("*.csv")
        shutil.copyfile(report, folder / "saida.csv")
        if "Finished task: 1/1 (animals_only) with 0 error(s)" not in (folder / "execucao.log").read_text(
            encoding="utf-8"
        ):
            raise RuntimeError(f"{scenario}: a tarefa nativa registrou erros")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=SOURCES)
    parser.add_argument("--saida", type=Path, default=BASE / "cenarios")
    args = parser.parse_args()
    for captured in (False, True):
        run(args.scenario, captured, args.saida)
    folder = args.saida / args.scenario
    controls = (folder / "controle/saida.csv").read_bytes()
    assert controls == (folder / "captura/saida.csv").read_bytes()
    print(args.scenario, hashlib.sha256(controls).hexdigest(), "CSV identical")


if __name__ == "__main__":
    main()
