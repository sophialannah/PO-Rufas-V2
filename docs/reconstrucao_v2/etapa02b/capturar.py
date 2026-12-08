"""Run the unmodified simulator and observe selection and application boundaries."""

import argparse
from dataclasses import asdict
from pathlib import Path
import sys
from unittest.mock import patch

from docs.reconstrucao_v2.etapa01b.auditar import capture, serializable, write_json
from RUFAS.biophysical.animal.pen import Pen
from RUFAS.main import main as run_rufas


def observe(groups):
    finalize = Pen._finalize_ration_outcome
    apply_supply = Pen.set_animal_nutritional_supply

    def observed_finalize(pen, solution, is_ration_defined_by_user, pen_available_feeds, info_map):
        group = groups[-1]
        group["native_application_feed_order"] = [feed.rufas_id for feed in pen_available_feeds]

        def observed_supply(active_pen, feeds_used, ration_formulation):
            group["application"] = {
                "ration": serializable(ration_formulation),
                "animals": [
                    {
                        "body_weight": animal.body_weight,
                        "enteric_methane": animal.enteric_methane,
                        "urinary_nitrogen": animal.digestive_system.manure_excretion.urine_nitrogen,
                    }
                    for animal in active_pen.animals_in_pen.values()
                ],
                "requirements": asdict(active_pen.average_nutrition_requirements),
            }
            apply_supply(active_pen, feeds_used, ration_formulation)
            group["application"]["average_supply"] = asdict(active_pen.average_nutrition_supply)

        with patch.object(Pen, "set_animal_nutritional_supply", observed_supply):
            return finalize(pen, solution, is_ration_defined_by_user, pen_available_feeds, info_map)

    return patch.object(Pen, "_finalize_ration_outcome", observed_finalize)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("rufas_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    sys.argv = [sys.argv[0], *args.rufas_args]
    groups = []
    try:
        with capture(groups), observe(groups):
            run_rufas()
    finally:
        write_json(args.output, groups)


if __name__ == "__main__":
    main()
