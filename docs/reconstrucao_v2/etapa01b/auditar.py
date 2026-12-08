"""Capture or replay the official ration optimizer without editing RuFaS."""

import argparse
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, is_dataclass
from enum import Enum
import inspect
import json
import math
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch

import numpy as np
import scipy
from scipy.optimize._slsqp_py import _minimize_slsqp

from RUFAS.biophysical.animal.animal import Animal
from RUFAS.biophysical.animal.data_types.animal_combination import AnimalCombination
from RUFAS.biophysical.animal.data_types.nutrition_data_structures import NutritionRequirements
from RUFAS.biophysical.animal.pen import Pen
from RUFAS.biophysical.animal.ration import ration_optimizer as native
from RUFAS.biophysical.animal.ration.amino_acid import EssentialAminoAcidRequirements
from RUFAS.data_structures.feed_storage_to_animal_connection import (
    Feed, FeedCategorization, FeedComponentType, NASEMFeed, NRCFeed, NutrientStandard,
)
from RUFAS.main import main as run_rufas
from RUFAS.simulation_engine import SimulationEngine
from RUFAS.units import MeasurementUnits


def serializable(value):
    if is_dataclass(value):
        return serializable(asdict(value))
    if isinstance(value, Enum):
        return value.name
    if isinstance(value, np.ndarray):
        return serializable(value.tolist())
    if isinstance(value, np.generic):
        return serializable(value.item())
    if isinstance(value, dict):
        return {str(key): serializable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [serializable(item) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value


def write_json(path, payload):
    Path(path).write_text(
        json.dumps(serializable(payload), indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def snapshot(config, x0, bounds, constraints, method):
    defaults = inspect.signature(_minimize_slsqp).parameters
    return serializable({
        "scipy": scipy.__version__,
        "method": method,
        "solver_options_passed": {},
        "slsqp_defaults": {key: defaults[key].default for key in ("ftol", "maxiter", "eps")},
        "standard": config.nutrient_standard,
        "category": config.animal_combination,
        "body_weight_kg": config.pen_average_body_weight,
        "enteric_methane_g": config.pen_average_enteric_methane,
        "urine_nitrogen_kg": config.pen_average_urine_nitrogen,
        "requirements": config.animal_requirements,
        "initial_dmi_kg": config.initial_dry_matter_requirement,
        "initial_protein_g": config.initial_protein_requirement,
        "dmi_constraint_fraction": config.dmi_constraint_fraction,
        "feeds": [{"type": type(feed).__name__, "fields": feed} for feed in config.feeds_used],
        "quantity_units": "kg MS/animal/dia",
        "price_units": "UM/kg MS",
        "constraints": [{"name": item["fun"].__name__, "type": item["type"]} for item in constraints],
        "x0": x0,
        "bounds": bounds,
    })


def restore(instance):
    requirements = dict(instance["requirements"])
    requirements["essential_amino_acids"] = EssentialAminoAcidRequirements(
        **requirements["essential_amino_acids"]
    )
    types = {cls.__name__: cls for cls in (Feed, NASEMFeed, NRCFeed)}
    feeds = []
    for entry in instance["feeds"]:
        fields = dict(entry["fields"])
        fields["feed_type"] = FeedComponentType[fields["feed_type"]]
        fields["units"] = MeasurementUnits[fields["units"]]
        if "Fd_Category" in fields:
            fields["Fd_Category"] = FeedCategorization[fields["Fd_Category"]]
        feeds.append(types[entry["type"]](**fields))
    category = AnimalCombination[instance["category"]]
    config = native.RationConfig(
        NutrientStandard[instance["standard"]], NutritionRequirements(**requirements),
        feeds, instance["initial_dmi_kg"], instance["initial_protein_g"],
        instance["body_weight_kg"], instance["enteric_methane_g"], instance["urine_nitrogen_kg"],
        category,
    )
    config.dmi_constraint_fraction = instance["dmi_constraint_fraction"]
    optimizer = native.RationOptimizer()
    optimizer.set_constraints(config)
    rules = optimizer._select_constraints(category)
    assert [item["fun"].__name__ for item in rules] == [item["name"] for item in instance["constraints"]]
    return config, rules


def evaluate(instance, config, rules, vector):
    x = np.asarray(vector, dtype=float)
    bounds = np.asarray(instance["bounds"], dtype=float)
    if x.shape != (len(config.feeds_used),) or not np.isfinite(x).all():
        raise ValueError("Forneça um vetor finito na ordem e no tamanho da instância.")
    residuals = {}
    for rule in rules:
        name = rule["fun"].__name__
        try:
            value = float(rule["fun"](x, config))
            residuals[name] = value if math.isfinite(value) else None
        except (ArithmeticError, ValueError):
            residuals[name] = None
    lower = x - bounds[:, 0]
    upper = bounds[:, 1] - x
    cost = math.fsum(float(qty) * feed.purchase_cost for qty, feed in zip(x, config.feeds_used))
    return {
        "objective": native.RationOptimizer.objective(x, config),
        "independent_cost": cost,
        "constraints": residuals,
        "lower_slacks": lower,
        "upper_slacks": upper,
        "strictly_feasible": bool(
            (lower >= 0).all() and (upper >= 0).all()
            and all(item is not None and item >= 0 for item in residuals.values())
        ),
    }


@contextmanager
def capture_requirements(examples):
    """Record one actual call per requirement function and physiological class."""
    calculators = {
        "nrc_requirements_calculator.py", "nasem_requirements_calculator.py",
        "nutrition_requirements_calculator.py", "calf_ration_manager.py", "amino_acid.py",
    }
    entry = Animal.calculate_nutrition_requirements.__code__
    previous = sys.getprofile()
    current = None

    def sample(frame, event, value):
        nonlocal current
        code = frame.f_code
        if code is entry:
            if event == "call":
                animal = frame.f_locals["self"]
                current = (animal.animal_type.name, animal.nutrient_standard.name)
            elif event == "return":
                current = None
            return
        if current is None or event != "return" or value is None or code.co_name.startswith("__"):
            return
        filename = Path(code.co_filename).name
        if filename not in calculators or code.co_name.startswith("<"):
            return
        label = "/".join((*current, filename, code.co_name))
        if label in examples:
            return
        names = code.co_varnames[:code.co_argcount + code.co_kwonlyargcount]
        arguments = {
            name: frame.f_locals[name] for name in names if name not in ("self", "cls")
        }
        examples[label] = serializable({"arguments": arguments, "result": value})

    sys.setprofile(sample)
    try:
        yield
    finally:
        sys.setprofile(previous)


@contextmanager
def capture(groups):
    engine_formulate = SimulationEngine._formulate_ration
    pen_formulate = Pen.formulate_optimized_ration
    minimize = native.minimize
    context = {"date": None, "pen": None}

    def formulate_day(engine):
        previous = context["date"]
        context["date"] = engine.time.current_date.date().isoformat()
        try:
            return engine_formulate(engine)
        finally:
            context["date"] = previous

    def formulate_pen(pen, *args, **kwargs):
        arguments = inspect.signature(pen_formulate).bind(pen, *args, **kwargs).arguments
        group = {
            "date": context["date"], "day": arguments["simulation_day"],
            "pen": pen.id, "animals": len(pen.animals_in_pen), "attempts": [],
            "previous_ration": serializable(pen.ration),
            "user_defined": arguments["is_ration_defined_by_user"],
        }
        groups.append(group)
        context["pen"] = group
        try:
            result = pen_formulate(pen, *args, **kwargs)
        except Exception as error:
            group["error"] = str(error)
            raise
        else:
            evaluation = pen.average_nutrition_evaluation
            group["applied_ration"] = serializable(pen.ration)
            group["applied_evaluation"] = serializable(evaluation)
            group["approved"] = (
                evaluation.is_valid_cow_ration if pen.animal_combination is AnimalCombination.LAC_COW
                else evaluation.is_valid_heifer_ration
            )
            if group["attempts"]:
                solution = group["attempts"][-1]["result"]
                group["selection"] = (
                    "solver" if solution["success"] else "user_defined_fallback" if group["user_defined"]
                    else "previous_ration"
                )
            return result
        finally:
            context["pen"] = None

    def traced_minimize(fun, x0, *, method, bounds, constraints, args):
        group = context["pen"]
        instance = snapshot(args, x0, bounds, constraints, method)
        start = perf_counter()
        result = minimize(fun, x0, method=method, bounds=bounds, constraints=constraints, args=args)
        elapsed = perf_counter() - start
        group["attempts"].append({
            "instance": instance, "result": serializable(dict(result)),
            "elapsed_seconds": elapsed,
        })
        return result

    with ExitStack() as stack:
        stack.enter_context(patch.object(SimulationEngine, "_formulate_ration", formulate_day))
        stack.enter_context(patch.object(Pen, "formulate_optimized_ration", formulate_pen))
        stack.enter_context(patch.object(native, "minimize", traced_minimize))
        yield


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture_command = commands.add_parser("capturar")
    capture_command.add_argument("--exigencias", help="Record real numerical requirement examples to JSON.")
    capture_command.add_argument("output")
    capture_command.add_argument("rufas_args", nargs=argparse.REMAINDER)
    replay_command = commands.add_parser("reproduzir")
    replay_command.add_argument("instance")
    replay_command.add_argument("output")
    replay_command.add_argument("--vetor", type=json.loads)
    args = parser.parse_args()
    if args.command == "reproduzir":
        instance = json.loads(Path(args.instance).read_text(encoding="utf-8"))
        config, rules = restore(instance)
        if args.vetor is not None:
            write_json(args.output, evaluate(instance, config, rules, args.vetor))
            return
        result = native.minimize(
            native.RationOptimizer.objective, np.asarray(instance["x0"]), method=instance["method"],
            bounds=instance["bounds"], constraints=rules, args=config,
        )
        write_json(args.output, {"result": dict(result), "evaluation": evaluate(instance, config, rules, result.x)})
        return
    groups = []
    examples = {}
    sys.argv = [sys.argv[0], *args.rufas_args]
    try:
        with ExitStack() as stack:
            stack.enter_context(capture(groups))
            if args.exigencias:
                stack.enter_context(capture_requirements(examples))
            run_rufas()
    finally:
        for group in groups:
            for attempt in group["attempts"]:
                instance = attempt["instance"]
                config, rules = restore(instance)
                vector = attempt["result"]["x"]
                attempt["raw_evaluation"] = evaluate(instance, config, rules, vector)
                attempt["rounded_evaluation"] = evaluate(
                    instance, config, rules, [round(value, 6) for value in vector],
                )
        write_json(args.output, groups)
        if args.exigencias:
            write_json(args.exigencias, examples)


if __name__ == "__main__":
    main()
