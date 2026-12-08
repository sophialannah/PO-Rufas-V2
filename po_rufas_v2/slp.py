"""Sequential linear programming using only HiGHS for optimization."""

from dataclasses import dataclass
from time import perf_counter

import numpy as np
from scipy.optimize import linprog

from RUFAS.biophysical.animal.animal_module_constants import AnimalModuleConstants as Constants
from RUFAS.data_structures.feed_storage_to_animal_connection import FeedComponentType

from .experiment import COST_TOLERANCE, TOLERANCE, UNITS


LP_METHOD = "highs-ds"
LP_OPTIONS = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9}
POLICY = {"max_iterations": 60, "initial_radius": 0.5, "minimum_radius": 1e-7,
          "maximum_radius": 4.0, "minimum_ratio": 0.1, "derivative_step": 1e-5,
          "stationarity_radius": 1e-3}
MERIT_SCALE = {"kg MS": 10.0, "g": 1000.0, "Mcal": 50.0, "p.p.": 10.0}
AFFINE = {"calcium_constraint", "phosphorus_constraint", "DMI_constraint_upper", "DMI_constraint_lower"}


@dataclass
class Model:
    x0: np.ndarray
    bounds: np.ndarray
    prices: np.ndarray
    residuals: object
    names: tuple
    units: tuple
    equality: np.ndarray
    affine: dict
    percentages: dict
    branch: object = lambda _: None
    dmi_floor: float = 0.0


def from_rufas(problem):
    config = problem.config
    names = tuple(rule["fun"].__name__ for rule in problem.rules)
    origin = np.zeros(len(config.feeds_used))
    basis = np.eye(len(origin))
    affine = {}
    for index, rule in enumerate(problem.rules):
        if names[index] in AFFINE:
            fun = rule["fun"]
            constant = fun(origin, config)
            affine[index] = (np.array([fun(row, config) - constant for row in basis]), constant)
    lower_index = names.index("DMI_constraint_lower")
    floor = -affine[lower_index][1]
    ndf = np.asarray(config.NDF_list)
    forage = np.array([feed.feed_type is FeedComponentType.FORAGE for feed in config.feeds_used])
    percent_rows = {
        "NDF_constraint_lower": ndf - Constants.MINIMUM_RATION_NDF,
        "NDF_constraint_upper": Constants.MAXIMUM_RATION_NDF - ndf,
        "forage_NDF_constraint": ndf * forage - Constants.MINIMUM_RATION_FORAGE_NDF,
        "fat_constraint": Constants.MAXIMUM_RATION_FAT - np.asarray(config.EE_list),
    }
    percentages = {names.index(name): row for name, row in percent_rows.items()} if floor > TOLERANCE["kg MS"] else {}
    tdn = np.asarray(config.TDN_list)
    weight = config.pen_average_body_weight

    def branch(x):
        dmi = sum(x)
        if dmi <= 0 or weight <= 0:
            return "outside-domain"
        total = sum(qty * content * 0.01 for qty, content in zip(x, tdn))
        percent = total / dmi * 100
        if percent < 60:
            return "tdn-below-60"
        if total < 0.035 * weight**0.75:
            return "tdn-below-mass"
        discount = (percent - (0.18 * percent - 10.3) * (total / (0.035 * (0.96 * weight)**0.75) - 1)) / percent
        return "discount-floor" if discount <= Constants.MINIMUM_TDN_DISCOUNT else "discount-active"

    return Model(
        np.asarray(problem.data["x0"]), problem.bounds.copy(), np.asarray(config.price_list),
        problem.original_residuals, names, tuple(UNITS[name] for name in names),
        np.array([rule["type"] == "eq" for rule in problem.rules]), affine, percentages,
        branch, floor if percentages else 0.0,
    )


def violations(model, residuals):
    return np.where(model.equality, np.abs(residuals), np.maximum(0, -residuals))


def box_ok(model, x, tolerance=0.0):
    low, high = model.bounds.T
    return bool(np.all(x >= low - tolerance) and np.all(x <= high + tolerance))


def feasible(model, x, residuals):
    return bool(
        np.isfinite(x).all() and np.isfinite(residuals).all() and box_ok(model, x, TOLERANCE["kg MS"])
        and np.all(violations(model, residuals) <= [TOLERANCE[unit] for unit in model.units])
    )


def box_certificate(model):
    for index, (row, constant) in model.affine.items():
        low, high = model.bounds.T
        upper = float(row @ np.where(row >= 0, high, low) + constant)
        lower = float(row @ np.where(row >= 0, low, high) + constant)
        tol = TOLERANCE[model.units[index]]
        if upper < -tol or model.equality[index] and lower > tol:
            return {"row": model.names[index], "unit": model.units[index], "lower": lower, "upper": upper}
    return None


def linearize(model, x, values, evaluate, scales):
    """Estimate one-sided Jacobians at h and h/2, inside box and same TDN regime."""
    x = np.asarray(x, dtype=float)
    jac = np.zeros((len(values), len(x)))
    errors = np.zeros_like(jac)
    missing = []
    regime = model.branch(x)
    switched_probe = False
    nonlinear = set(range(len(values))) - model.affine.keys() - model.percentages.keys()
    if nonlinear:
        indices = sorted(nonlinear)
        for i, scale in enumerate(scales):
            low, high = model.bounds[i]
            if low == high:
                continue
            best = None
            for sign in (1, -1):
                room = high - x[i] if sign == 1 else x[i] - low
                h = min(POLICY["derivative_step"] * scale, room)
                if h < 1e-10 * scale:
                    continue
                a, b = x.copy(), x.copy()
                a[i] += sign * h
                b[i] += sign * h / 2
                if model.branch(a) != regime or model.branch(b) != regime:
                    switched_probe = True
                    continue
                v1, v2 = evaluate(a), evaluate(b)
                if np.isfinite(v1).all() and np.isfinite(v2).all():
                    coarse = (v1 - values) / (sign * h)
                    fine = (v2 - values) / (sign * h / 2)
                    discrepancy = np.abs(fine - coarse)
                    if best is None or h > best[0]:
                        best = h, fine, discrepancy
                    if h == POLICY["derivative_step"] * scale:
                        break
            if best is None:
                missing.append(i)
            else:
                jac[indices, i] = best[1][indices]
                errors[indices, i] = best[2][indices]
    intercept = values.copy()
    divisors = np.ones(len(values))
    for index, (row, offset) in model.affine.items():
        jac[index], intercept[index] = row, row @ x + offset
    for index, row in model.percentages.items():
        jac[index], intercept[index] = row, row @ x
        divisors[index] = sum(x)
    return intercept, jac, divisors, errors, missing, switched_probe


def subproblem(model, x, intercept, jac, divisors, radius, scales, restoring, missing):
    """Build LP rows, with nonnegative elastic variables used only in restoration."""
    n, m = len(x), len(intercept)
    scale = divisors * [MERIT_SCALE[unit] for unit in model.units]
    matrix = jac * scales / scale[:, None]
    constants = intercept / scale
    dlow = np.maximum((model.bounds[:, 0] - x) / scales, -radius)
    dhigh = np.minimum((model.bounds[:, 1] - x) / scales, radius)
    dlow[missing], dhigh[missing] = 0, 0
    extra = m if restoring else 0
    a_ub, b_ub, a_eq, b_eq = [], [], [], []
    for index, (row, constant, equality) in enumerate(zip(matrix, constants, model.equality)):
        padded = np.r_[row, np.zeros(extra)]
        if equality and not restoring:
            a_eq.append(padded)
            b_eq.append(-constant)
            continue
        for sign in ((1, -1) if equality else (1,)):
            line = -sign * padded
            if restoring:
                line[n + index] = -1
            a_ub.append(line)
            b_ub.append(sign * constant)
    if model.dmi_floor > 0:
        # The safeguard is strictly weaker than the original positive intake lower bound.
        a_ub.append(np.r_[-scales, np.zeros(extra)])
        b_ub.append(sum(x) - 0.01 * model.dmi_floor)
    objective = np.r_[np.zeros(n), np.ones(m)] if restoring else model.prices * scales
    return objective, {
        "A_ub": np.asarray(a_ub) if a_ub else None, "b_ub": np.asarray(b_ub) if b_ub else None,
        "A_eq": np.asarray(a_eq) if a_eq else None, "b_eq": np.asarray(b_eq) if b_eq else None,
        "bounds": [*zip(dlow, dhigh), *[(0, None)] * extra],
    }


def optimize(model, *, max_iterations=POLICY["max_iterations"]):
    start = perf_counter()
    counters = dict(highs_calls=0, lp_solved=0, lp_infeasible=0, highs_internal_iterations=0,
                    evaluations=0, restoration_iterations=0, accepted=0, rejected=0,
                    slsqp_calls=0, trust_constr_calls=0)
    trace = []

    def evaluate(vector):
        counters["evaluations"] += 1
        try:
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                return np.asarray(model.residuals(vector), dtype=float)
        except (ArithmeticError, ValueError):
            return np.full(len(model.names), np.nan)

    x = np.array(model.x0, dtype=float)
    scales = np.maximum(1, np.abs(x))
    radius = POLICY["initial_radius"]
    certificate = box_certificate(model)
    values = evaluate(x)
    best = x.copy() if feasible(model, x, values) else None
    best_after_rounding = None
    if best is not None:
        rounded_start = np.array([round(value, 6) for value in x])
        if feasible(model, rounded_start, evaluate(rounded_start)):
            best_after_rounding = x.copy()
    last_candidate = None
    termination = "limite_iteracoes"
    merit_scale = np.array([MERIT_SCALE[unit] for unit in model.units])
    scales = np.minimum(scales, np.maximum(1, model.bounds[:, 1] - model.bounds[:, 0]))
    for number in range(1, max_iterations + 1):
        if certificate:
            termination = "inviabilidade_comprovada"
            break
        if not np.isfinite(values).all() or not box_ok(model, x):
            termination = "falha_numerica"
            break
        restoring = not feasible(model, x, values)
        counters["restoration_iterations"] += int(restoring)
        intercept, jac, divisors, errors, missing, switched = linearize(model, x, values, evaluate, scales)
        objective, lp = subproblem(model, x, intercept, jac, divisors, radius, scales, restoring, missing)
        tick = perf_counter()
        result = linprog(objective, method=LP_METHOD, options=LP_OPTIONS, **lp)
        counters["highs_calls"] += 1
        counters["highs_internal_iterations"] += result.nit or 0
        entry = {
            "iteration": number, "phase": "restauracao" if restoring else "custo",
            "x": x.copy(), "residuals_current": values.copy(), "objective_current": float(model.prices @ x),
            "radius": radius, "scale_x": scales, "highs_status": result.status,
            "highs_message": result.message, "highs_internal_iterations": result.nit,
            "lp_seconds": perf_counter() - tick, "tdn_branch": model.branch(x),
            "jacobian": jac, "model_intercept": intercept, "derivative_difference": errors,
            "blocked_columns": missing, "probe_changed_branch": switched,
        }
        if not result.success:
            counters["lp_infeasible"] += int(result.status == 2)
            entry.update(accepted=False, reason="lp_inviavel" if result.status == 2 else "falha_lp")
            if result.status != 2:
                termination = "falha_numerica"
            radius *= 0.5
        else:
            counters["lp_solved"] += 1
            direction = result.x[:len(x)] * scales
            proposed = x + direction
            candidate = np.clip(proposed, *model.bounds.T)
            last_candidate = candidate.copy()
            actual = evaluate(candidate)
            candidate_ok = feasible(model, candidate, actual)
            if candidate_ok and (best is None or model.prices @ candidate < model.prices @ best):
                best = candidate.copy()
            prediction = intercept + jac @ (candidate - x)
            for index in model.percentages:
                prediction[index] /= sum(candidate)
            raw_cost = float(model.prices @ candidate)
            cost_gain = float(model.prices @ (x - candidate))
            crossed = model.branch(candidate) != model.branch(x)
            if restoring:
                current_merit = float(sum(violations(model, values) / merit_scale))
                predicted_gain = current_merit - float(sum(violations(model, prediction) / merit_scale))
                actual_gain = current_merit - float(sum(violations(model, actual) / merit_scale))
                accepted = candidate_ok or bool(actual_gain > 1e-12 and (crossed or actual_gain >= POLICY["minimum_ratio"] * max(0, predicted_gain)))
            else:
                predicted_gain = float(-model.prices @ direction)
                actual_gain = cost_gain
                accepted = candidate_ok and cost_gain > COST_TOLERANCE
                stable = np.all(errors * scales <= 1e-3 * np.maximum(1, abs(jac * scales)))
                if (candidate_ok and abs(cost_gain) <= COST_TOLERANCE
                        and np.max(abs(direction / scales)) <= 1e-5
                        and not crossed and not switched and not missing and stable
                        and radius >= POLICY["stationarity_radius"]):
                    termination = "convergente_viavel"
            ratio = actual_gain / predicted_gain if predicted_gain > 0 else None
            rounded = np.array([round(value, 6) for value in candidate])
            rounded_values = evaluate(rounded)
            rounded_ok = feasible(model, rounded, rounded_values)
            if candidate_ok and rounded_ok and (
                best_after_rounding is None or model.prices @ rounded
                < model.prices @ np.array([round(value, 6) for value in best_after_rounding])
            ):
                best_after_rounding = candidate.copy()
            entry.update(
                direction=direction, candidate=candidate, predicted_residuals=prediction,
                projection_delta=candidate - proposed,
                residuals_candidate=actual, prediction_error=actual - prediction,
                objective_predicted=entry["objective_current"] + float(model.prices @ direction),
                objective_candidate=raw_cost, rounded=rounded, rounded_residuals=rounded_values,
                objective_rounded=float(model.prices @ rounded), rounded_feasible=rounded_ok,
                candidate_feasible=candidate_ok, crossed_branch=crossed,
                predicted_reduction=predicted_gain, observed_reduction=actual_gain, ratio=ratio,
                accepted=accepted, reason=(
                    "restauracao" if accepted and restoring else "custo_e_viabilidade" if accepted
                    else "candidata_inviavel" if not candidate_ok else "sem_melhoria_suficiente"
                ),
                artificial_slacks=result.x[len(x):],
            )
            if accepted:
                x, values = candidate, actual
                if crossed or ratio is not None and ratio < 0.25:
                    radius *= 0.5
                elif ratio is not None and ratio >= 0.75 and np.max(abs(direction / scales)) >= 0.8 * radius:
                    radius = min(POLICY["maximum_radius"], 2 * radius)
            else:
                radius *= 0.5
        counters["accepted" if entry["accepted"] else "rejected"] += 1
        entry.update(next_radius=radius, best_cost=float(model.prices @ best) if best is not None else None)
        trace.append(entry)
        if termination in ("convergente_viavel", "falha_numerica"):
            break
        if radius < POLICY["minimum_radius"]:
            termination = "estagnacao" if best is not None else "falha_restauracao"
            break
    if certificate:
        termination = "inviabilidade_comprovada"
    if termination == "convergente_viavel":
        classification = termination
    elif best is not None:
        classification = "viavel_sem_convergencia"
    elif certificate:
        classification = termination
    else:
        classification = "nenhuma_solucao_viavel_encontrada"
    return {
        "x": best if best is not None else x, "best_feasible": best,
        "best_with_feasible_rounding": best_after_rounding,
        "last_candidate": last_candidate, "terminal_x": x, "classification": classification,
        "termination": termination, "certificate": certificate, "counters": counters,
        "iterations": len(trace), "solver_seconds": perf_counter() - start, "trace": trace,
    }
