"""Isolated operational checks. Quantities are in kg of dry matter."""

from itertools import combinations_with_replacement, product
import math

import numpy as np

from RUFAS.data_structures.feed_storage_to_animal_connection import RequestedFeed

from .applied import native_round
from .experiment import validate


GRID = 1_000_000


def repair(problem, vector, budget=4):
    """Minimize integer L1 distance, then minimize absolute cost change."""
    rounded = np.array(list(native_round(problem, np.asarray(vector, dtype=float)).values()))
    before = validate(problem, rounded)
    if before["feasible"] and (rounded >= 0).all():
        return {"status": "unchanged", "before": before, "after": before, "ticks": [0] * len(rounded), "checked": 0}
    origin = np.rint(rounded * GRID).astype(np.int64)
    checked = 0
    from .slp import feasible, from_rufas

    model = from_rufas(problem)
    for radius in range(1, budget + 1):
        best = None
        seen = set()
        for indices in combinations_with_replacement(range(len(origin)), radius):
            for signs in product((-1, 1), repeat=radius):
                delta = np.zeros(len(origin), dtype=int)
                np.add.at(delta, list(indices), signs)
                key = tuple(delta)
                if sum(abs(delta)) != radius or key in seen:
                    continue
                seen.add(key)
                candidate = (origin + delta) / GRID
                if np.any(candidate < np.maximum(0, problem.bounds[:, 0])) or np.any(candidate > problem.bounds[:, 1]):
                    continue
                checked += 1
                with np.errstate(all="ignore"):
                    try:
                        residuals = problem.original_residuals(candidate)
                    except (ArithmeticError, ValueError):
                        continue
                if not feasible(model, candidate, residuals):
                    continue
                score = (abs(problem.objective(candidate) - before["objective"]), key)
                if best is None or score < best[0]:
                    best = score, candidate
        if best is not None:
            _, candidate = best
            applied = list(native_round(problem, candidate).values())
            after = validate(problem, applied)
            assert after["feasible"]
            return {"status": "repaired", "before": before, "after": after, "ticks": list(best[0][1]),
                    "checked": checked}
    return {"status": "not_found_in_budget", "before": before, "after": None, "ticks": None, "checked": checked}


def herd_request(pens):
    total = RequestedFeed({})
    for record in pens.values():
        total += RequestedFeed({int(key): value for key, value in record["ration"].items()}) * record["animals"]
    return total.requested_feed


def daily_replay(state, demand):
    """Reproduce the daily request boundary using observed FIFO lot masses."""
    ids = set(map(int, state["prices"])) | set(demand)
    initial = {kind: {int(k): v for k, v in source.items()} for kind, source in state["initial"].items()}
    prices = {int(k): v for k, v in state["prices"].items()}
    limits = {int(k): v for k, v in state["allowances"].items()}
    lots = {kind: {int(k): list(values) for k, values in source.items()} for kind, source in state["lots"].items()}
    shortage = {}
    for key, quantity in demand.items():
        if not math.isfinite(quantity) or quantity < 0:
            raise ValueError("Demanda física inválida.")
        missing = max(0.0, quantity - sum(source.get(key, 0) for source in initial.values()))
        if key not in prices or missing > limits.get(key, 0) + 1e-6:
            shortage[key] = missing
    purchases = dict.fromkeys(ids, 0.0)
    fed = {kind: dict.fromkeys(ids, 0.0) for kind in initial}
    final = {kind: {key: source.get(key, 0.0) for key in ids} for kind, source in initial.items()}
    unmet = {}
    if not shortage:
        for key, quantity in demand.items():
            purchases[key] = max(0.0, quantity - sum(source.get(key, 0) for source in initial.values()))
            final["purchased"][key] += purchases[key]
            remaining = quantity
            for kind in ("farmgrown", "purchased"):
                queue = lots[kind].get(key, [])
                if kind == "purchased" and purchases[key] > 0:
                    queue = [*queue, purchases[key]]
                for amount in queue:
                    if remaining <= 1e-3:
                        break
                    if amount <= 1e-3:
                        continue
                    deducted = min(remaining, amount)
                    remaining -= deducted
                    fed[kind][key] += deducted
                    final[kind][key] -= deducted
            if remaining > 1e-3:
                unmet[key] = remaining
    balances = {kind: {key: final[kind][key] - (
        initial[kind].get(key, 0) + (purchases[key] if kind == "purchased" else 0) - fed[kind][key]
    ) for key in ids} for kind in initial}
    return {"feasible": not shortage and not unmet, "demand": demand, "purchase_shortages": shortage,
            "deduction_shortages": unmet, "purchases": purchases, "fed": fed, "final": final,
            "mass_balance_residual": balances,
            "purchase_usd": math.fsum(amount * prices.get(key, 0) for key, amount in purchases.items()),
            "fed_at_purchase_prices_usd": math.fsum(amount * prices.get(key, 0)
                                                    for source in fed.values() for key, amount in source.items()),
            "stock_at_purchase_prices_usd": math.fsum(amount * prices.get(key, 0)
                                                      for source in final.values() for key, amount in source.items())}


def policies(converged, rounded_feasible, operational, approval):
    return {
        "A": {"accept_candidate": bool(converged), "reason": "solver_success" if converged else "native_failure_route"},
        "B": {"accept_candidate": bool(rounded_feasible), "reason": (
            "feasible_processed" if rounded_feasible else "processed_infeasible")},
        "C": {"accept_candidate": bool(rounded_feasible and operational is True and approval is True),
              "reason": "requires_processed_feasibility_inventory_and_positive_opinion"},
    }


def nutrition_reasons(nutrition, category):
    if nutrition is None:
        return None
    values = nutrition["evaluation"]
    reasons = [key for key in ("metabolizable_protein", "ndf_percent", "fat_percent", "dry_matter")
               if values[key] != 0]
    minimum = ["maintenance_energy", "growth_energy", "calcium", "phosphorus", "forage_ndf_percent"]
    if category == "LAC_COW":
        minimum.extend(("total_energy", "lactation_energy"))
    reasons.extend(key for key in minimum if values[key] is None or values[key] < 0)
    assert bool(reasons) == (not nutrition["approved"])
    return reasons
