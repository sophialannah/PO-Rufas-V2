"""Compare native nutrition opinions across the frozen replay contexts."""

import json

from po_rufas_v2.applied import replay_nutrition
from po_rufas_v2.etapa03 import load
from po_rufas_v2.etapa04 import BASE, atomic
from po_rufas_v2.etapa04b import FOLDER
from po_rufas_v2.experiment import Instance


def main():
    capture = load(BASE / "freestall-validado/captura/estado.json")
    rows = []
    for index, group in enumerate(capture["groups"]):
        name = f"freestall-dia{group['day']}-curral{group['pen']}-{index}"
        archived = load(BASE / "evidencias" / f"{name}.json")
        problem = Instance(name, json.dumps(archived["model"]).encode()).prepare()
        config = problem.config
        frozen = group["application"]["animals"]
        means = [{"body_weight": config.pen_average_body_weight, "enteric_methane": config.pen_average_enteric_methane,
                  "urinary_nitrogen": config.pen_average_urine_nitrogen}]
        for method, result in archived["case"]["methods"].items():
            raw = dict(zip((feed.rufas_id for feed in config.feeds_used), result["result"]["x"]))
            processed = {row["id"]: row["kg_ms"] for row in result["rounded"]["ingredients"]}
            rows.append({"instance": name, "method": method, "individual_count": len(frozen), "means": means,
                         "raw_individual": replay_nutrition(problem, raw, frozen),
                         "processed_individual": replay_nutrition(problem, processed, frozen),
                         "processed_means": replay_nutrition(problem, processed, means)})
    atomic(FOLDER / "diagnostico-contexto.json", rows)
    print(f"{len(rows)} comparações em contexto congelado")


if __name__ == "__main__":
    main()
