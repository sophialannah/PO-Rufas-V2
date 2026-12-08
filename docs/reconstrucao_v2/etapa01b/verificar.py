"""Check the archived reports and the three standalone replays."""

import hashlib
import json
from pathlib import Path


BASE = Path(__file__).resolve().parent
SCENARIOS = {
    "nrc": ("nrc", "validado"),
    "nasem": ("nasem", "validado"),
    "nrc-automatico": ("nrc", "automatico"),
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    for instance, (standard, label) in SCENARIOS.items():
        control = BASE / f"{standard}-controle-{label}"
        capture = BASE / f"{standard}-captura-{label}"
        for folder in (control, capture):
            for path, expected in load(folder / "entradas.json").items():
                assert sha256(Path(path)) == expected, path
        assert (control / "saida.csv").read_bytes() == (capture / "saida.csv").read_bytes(), instance
        expected_instance = load(BASE / f"instancia-{instance}.json")
        groups = load(capture / "telemetria.json")
        attempt = next(
            attempt for group in groups for attempt in group["attempts"]
            if attempt["instance"] == expected_instance
        )
        replay = load(BASE / f"replay-{instance}.json")
        assert replay["result"] == attempt["result"], instance
        assert replay["evaluation"] == attempt["raw_evaluation"], instance
        print(instance, sha256(control / "saida.csv"), "CSV and replay match")
    for standard, example_count, reference in (
        ("nrc", 52, "automatico"), ("nasem", 68, "validado"),
    ):
        control = BASE / f"{standard}-controle-exigencias" / "saida.csv"
        capture = BASE / f"{standard}-captura-exigencias"
        archived = BASE / f"{standard}-controle-{reference}" / "saida.csv"
        assert control.read_bytes() == (capture / "saida.csv").read_bytes() == archived.read_bytes()
        examples = load(capture / "exigencias.json")
        assert len(examples) == example_count
        assert len({key.split("/")[0] for key in examples}) == 6
        print(standard, example_count, "requirement examples, equal scientific reports")


if __name__ == "__main__":
    main()
