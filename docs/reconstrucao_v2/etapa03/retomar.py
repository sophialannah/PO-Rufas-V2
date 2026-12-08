"""Verify a completed comparison, or resume a stopped 45-instance export."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import scipy

from docs.reconstrucao_v2.etapa01b.auditar import write_json
from po_rufas_v2.etapa03 import METHODS, consolidate, corpus, load, print_case, solve_case
from po_rufas_v2.validation_02b import problem_key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--verificar", action="store_true")
    args = parser.parse_args()
    folder = args.folder
    metadata = load(folder / "ambiente.json")
    for name, expected in metadata["files_sha256"].items():
        actual = hashlib.sha256((Path("po_rufas_v2") / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Fonte diferente da execução arquivada: {name}")
    if (metadata["python"], metadata["numpy"], metadata["scipy"]) != (sys.version, np.__version__, scipy.__version__):
        raise ValueError("Ambiente diferente da execução arquivada.")
    snapshots, contexts = corpus()
    if metadata["instance_sha256"] != {name: entry.sha256 for name, entry in snapshots.items()}:
        raise ValueError("O exportador deve ter usado o corpus completo.")
    cases = []
    for name, instance in snapshots.items():
        path = folder / f"{name}.json"
        if path.exists():
            case = load(path)
        elif args.verificar:
            raise FileNotFoundError(path)
        else:
            group = contexts[problem_key(json.loads(instance.snapshot))]
            case = solve_case(instance, group, METHODS, metadata["repetitions"])
            write_json(path, case)
            print_case(case)
        assert case["instance"] == name and case["sha256"] == instance.sha256
        assert set(case["samples"]) == set(METHODS)
        assert all(len(entries) == metadata["repetitions"] for entries in case["samples"].values())
        result = case["methods"]["HiGHS-SLP"]["slp"]
        assert result["counters"]["highs_calls"] == len(result["trace"])
        assert result["counters"]["slsqp_calls"] == result["counters"]["trust_constr_calls"] == 0
        cases.append(case)
    if not args.verificar:
        consolidate(folder, cases)
    print(f"{len(cases)} instâncias verificadas", flush=True)


if __name__ == "__main__":
    main()
