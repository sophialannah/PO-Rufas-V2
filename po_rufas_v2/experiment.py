"""Load frozen RuFaS instances, solve them, and validate both methods."""

from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.optimize import BFGS, Bounds, NonlinearConstraint, minimize
from scipy.optimize._numdiff import approx_derivative

from docs.reconstrucao_v2.etapa01b.auditar import restore, serializable
from RUFAS.biophysical.animal.data_types.animal_combination import AnimalCombination
from RUFAS.biophysical.animal.nutrients.nutrition_evaluator import NutritionEvaluator
from RUFAS.biophysical.animal.nutrients.nutrition_supply_calculator import NutritionSupplyCalculator
from RUFAS.biophysical.animal.ration.ration_optimizer import RationOptimizer
from RUFAS.data_structures.feed_storage_to_animal_connection import NutrientStandard


AUDIT = Path(__file__).resolve().parents[1] / "docs/reconstrucao_v2/etapa01b"
INSTANCES = ("nrc-automatico", "nrc", "nasem")
METHODS = ("SLSQP", "trust-constr")
TOLERANCE = {"kg MS": 1e-6, "g": 1e-6, "Mcal": 1e-6, "p.p.": 1e-6}
COST_TOLERANCE = 1e-6
TRUST_OPTIONS = {"gtol": 1e-8, "xtol": 1e-8, "barrier_tol": 1e-8, "maxiter": 1000}
UNITS = {
    "NE_total_constraint": "Mcal",
    "NE_maintenance_and_activity_constraint": "Mcal",
    "NE_lactation_constraint": "Mcal",
    "NE_growth_constraint": "Mcal",
    "NASEM_net_energy_constraint": "Mcal",
    "calcium_constraint": "g",
    "phosphorus_constraint": "g",
    "protein_constraint_lower": "g",
    "protein_constraint_upper": "g",
    "NDF_constraint_lower": "p.p.",
    "NDF_constraint_upper": "p.p.",
    "forage_NDF_constraint": "p.p.",
    "fat_constraint": "p.p.",
    "DMI_constraint_lower": "kg MS",
    "DMI_constraint_upper": "kg MS",
}


@dataclass(frozen=True)
class Instance:
    identifier: str
    snapshot: bytes

    @classmethod
    def load(cls, identifier):
        if identifier not in INSTANCES:
            raise ValueError(f"Instância desconhecida: {identifier}")
        return cls(identifier, (AUDIT / f"instancia-{identifier}.json").read_bytes())

    @property
    def sha256(self):
        return hashlib.sha256(self.snapshot).hexdigest()

    def prepare(self):
        data = json.loads(self.snapshot)
        config, rules = restore(data)
        return Problem(data, config, rules, np.asarray(data["bounds"], dtype=float))


@dataclass
class Problem:
    data: dict
    config: object
    rules: list
    bounds: np.ndarray

    def objective(self, vector):
        return RationOptimizer.objective(vector, self.config)

    def original_residuals(self, vector):
        return np.array([rule["fun"](vector, *rule["args"]) for rule in self.rules], dtype=float)

    def trust_constraint(self):
        lower = np.zeros(len(self.rules))
        upper = np.array([0 if rule["type"] == "eq" else np.inf for rule in self.rules])

        def finite_residuals(vector):
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                values = self.original_residuals(vector)
            if not np.isfinite(values).all():
                raise FloatingPointError("Callback original retornou valor não finito.")
            return values

        return NonlinearConstraint(finite_residuals, lower, upper, jac="2-point", hess=BFGS())


def _dry_fraction(dry_matter_percent):
    fraction = np.asarray(dry_matter_percent) / 100
    if not np.isfinite(fraction).all() or (fraction <= 0).any() or (fraction > 1).any():
        raise ValueError("A fração seca deve estar no intervalo (0, 1].")
    return fraction


def as_fed_to_dry(quantity, dry_matter_percent):
    return np.asarray(quantity) * _dry_fraction(dry_matter_percent)


def dry_to_as_fed(quantity, dry_matter_percent):
    return np.asarray(quantity) / _dry_fraction(dry_matter_percent)


def native_nutrition(problem, vector):
    config = problem.config

    class RepresentativeSupply(NutritionSupplyCalculator):
        nutrient_standard = config.nutrient_standard

    try:
        with np.errstate(divide="raise", invalid="raise", over="raise"):
            supply = RepresentativeSupply.calculate_nutrient_supply(
                config.feeds_used,
                {feed.rufas_id: float(amount) for feed, amount in zip(config.feeds_used, vector)},
                config.pen_average_body_weight,
                config.pen_average_enteric_methane,
                config.pen_average_urine_nitrogen,
            )
            approved, evaluation = NutritionEvaluator.evaluate_nutrition_supply(
                config.animal_requirements, supply, config.animal_combination is AnimalCombination.LAC_COW,
            )
    except (ArithmeticError, ValueError) as error:
        return {"approved": None, "error": str(error)}
    return {
        "approved": approved, "supply": asdict(supply),
        "evaluation": asdict(evaluation), "report": evaluation.report,
    }


def validate(problem, vector):
    x = np.asarray(vector, dtype=float)
    if x.shape != (len(problem.config.feeds_used),) or not np.isfinite(x).all():
        raise ValueError("Vetor deve ter a dimensão da instância e conter apenas valores finitos.")
    rows = []

    def record(name, unit, value, kind="ineq"):
        finite = math.isfinite(value)
        violation = (abs(value) if kind == "eq" else max(0, -value)) if finite else None
        rows.append({
            "name": name, "unit": unit, "type": kind,
            "residual": value if finite else None, "violation": violation,
            "tolerance": TOLERANCE[unit],
        })

    for feed, amount, (lower, upper) in zip(problem.config.feeds_used, x, problem.bounds):
        if math.isfinite(lower):
            record(f"min_{feed.rufas_id}", "kg MS", float(amount - lower))
        if math.isfinite(upper):
            record(f"max_{feed.rufas_id}", "kg MS", float(upper - amount))
    for rule in problem.rules:
        name = rule["fun"].__name__
        try:
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                value = float(rule["fun"](x, *rule["args"]))
        except (ArithmeticError, ValueError):
            value = math.nan
        record(name, UNITS[name], value, rule["type"])
    maxima = {
        unit: max((row["violation"] for row in rows if row["unit"] == unit and row["violation"] is not None), default=0)
        for unit in TOLERANCE
    }
    normalized = max(maxima[unit] / tolerance for unit, tolerance in TOLERANCE.items())
    finite = all(row["violation"] is not None for row in rows)
    parcels = []
    for feed, qty, bounds in zip(problem.config.feeds_used, x, problem.bounds):
        parcels.append({
            "id": feed.rufas_id, "kg_ms": float(qty),
            "kg_mn": float(dry_to_as_fed(qty, feed.DM)),
            "preco_usd_kg_ms": feed.purchase_cost, "custo_usd": float(qty) * feed.purchase_cost,
            "lower_kg_ms": bounds[0], "upper_kg_ms": bounds[1],
        })
    independent = math.fsum(row["custo_usd"] for row in parcels)
    objective = problem.objective(x)
    return {
        "objective": objective, "independent_cost": independent, "cost_delta": independent - objective,
        "strictly_feasible": finite and normalized == 0,
        "feasible": finite and normalized <= 1,
        "max_violation_by_unit": maxima, "max_normalized_violation": normalized if finite else None,
        "residuals": rows, "ingredients": parcels,
        "requirements": asdict(problem.config.animal_requirements),
        "nutrition_at_pen_means": native_nutrition(problem, x),
    }


def solve(instance, method, start=None):
    tick = perf_counter()
    problem = instance.prepare()
    x0 = np.array(problem.data["x0"] if start is None else start, dtype=float)
    last_point = x0.copy()
    if method == "SLSQP":
        options = dict(bounds=problem.data["bounds"], constraints=problem.rules, args=problem.config)
        objective = RationOptimizer.objective
    elif method == "trust-constr":
        prices = np.asarray(problem.config.price_list)

        def monitor(point, state):
            nonlocal last_point
            last_point = point.copy()

        options = dict(
            bounds=Bounds(*problem.bounds.T), constraints=[problem.trust_constraint()],
            jac=lambda _: prices.copy(), hess=lambda _: np.zeros((len(prices), len(prices))),
            callback=monitor, options=TRUST_OPTIONS.copy(),
        )
        objective = problem.objective
    else:
        raise ValueError(f"Método desconhecido: {method}")
    start_solve = perf_counter()
    try:
        result = dict(minimize(objective, x0, method=method, **options))
    except FloatingPointError as error:
        result = {"x": last_point, "success": False, "status": None, "message": str(error)}
    end_solve = perf_counter()
    vector = np.asarray(result["x"], dtype=float)
    validation = instance.prepare()
    raw = validate(validation, vector)
    rounded = validate(instance.prepare(), [round(float(value), 6) for value in vector])
    return serializable({
        "method": method, "x0": x0, "result": result, "raw": raw, "rounded": rounded,
        "time": {"preparation": start_solve - tick, "solver": end_solve - start_solve,
                 "validation": perf_counter() - end_solve, "total": perf_counter() - tick},
    })


def confirm_reference(instance, run):
    archived = json.loads((AUDIT / f"replay-{instance.identifier}.json").read_text(encoding="utf-8"))
    result, expected = run["result"], archived["result"]
    errors = []
    if not np.allclose(result["x"], expected["x"], rtol=0, atol=TOLERANCE["kg MS"]):
        errors.append("vetor")
    if abs(result["fun"] - expected["fun"]) > COST_TOLERANCE:
        errors.append("objetivo")
    errors.extend(name for name in ("success", "status", "message", "nit", "nfev")
                  if result.get(name) != expected.get(name))
    residuals = {row["name"]: row for row in run["raw"]["residuals"]}
    for name, value in archived["evaluation"]["constraints"].items():
        row = residuals[name]
        if row["residual"] is None or abs(row["residual"] - value) > row["tolerance"]:
            errors.append(name)
    if errors:
        raise RuntimeError(f"Referência SLSQP divergente em {instance.identifier}: {', '.join(errors)}")


def derivative_diagnostics(problem, vector):
    x = np.asarray(vector)
    if (x < problem.bounds[:, 0]).any() or (x > problem.bounds[:, 1]).any():
        return {"available": False, "reason": "Vetor fora da caixa, sem diferenças finitas limitadas neste ponto."}
    step_sizes = (1e-5, 1e-6)
    estimates = [
        np.atleast_2d(approx_derivative(
            problem.original_residuals, x, method="3-point",
            abs_step=step * np.maximum(1, abs(x)), bounds=tuple(problem.bounds.T),
        ))
        for step in step_sizes
    ]
    coarse, fine = estimates
    rows = [
        {"name": rule["fun"].__name__, "unit": UNITS[rule["fun"].__name__],
         "max_delta_per_kg_ms": float(np.max(abs(a - b))),
         "max_fine_derivative_per_kg_ms": float(np.max(abs(b)))}
        for rule, a, b in zip(problem.rules, coarse, fine)
    ]
    return {"available": True, "relative_step_sizes": step_sizes, "rows": rows}


def calcium_box_certificate(problem):
    calcium = next(rule for rule in problem.rules if rule["fun"].__name__ == "calcium_constraint")
    lower, upper = problem.bounds.T
    lower_residual = calcium["fun"](lower, *calcium["args"])
    upper_residual = calcium["fun"](upper, *calcium["args"])
    # Calcium coefficients are fixed nonnegative composition times digestibility.
    # Thus the simultaneous upper corner maximizes this affine callback on the box.
    return {
        "lower_corner_residual_g": float(lower_residual),
        "upper_corner_residual_g": float(upper_residual),
        "certifies_infeasibility": bool(
            np.isfinite(upper).all() and all(feed.calcium >= 0 for feed in problem.config.feeds_used)
            and upper_residual < -TOLERANCE["g"]
        ),
    }


def segment_diagnostics(instance, alternative, original):
    x = np.asarray(alternative)
    direction = np.asarray(original) - x
    rows = []
    for proportion in (0, 1e-8, 1e-6, 1e-4, 0.01, 0.1, 0.5, 1):
        problem = instance.prepare()
        point = x + proportion * direction
        evaluation = validate(problem, point)
        tdn_kg = float(np.dot(point, problem.config.TDN_list) / 100)
        feeds = RationOptimizer.convert_decision_vec_to_feeds(problem.config, point)
        rows.append({
            "fraction_towards_slsqp": proportion, "objective": evaluation["objective"],
            "feasible": evaluation["feasible"], "max_violation_by_unit": evaluation["max_violation_by_unit"],
            "tdn_percent": 100 * tdn_kg / float(sum(point)),
            "nrc_intake_discount": NutritionSupplyCalculator.calculate_nutrient_intake_discount(
                feeds, problem.config.pen_average_body_weight,
            ),
        })
    return rows
