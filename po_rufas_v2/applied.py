"""Replay a diet with the individual animal state observed during application."""

from dataclasses import asdict
from functools import reduce

from RUFAS.biophysical.animal.data_types.animal_combination import AnimalCombination
from RUFAS.biophysical.animal.data_types.nutrition_data_structures import NutritionSupply
from RUFAS.biophysical.animal.nutrients.nutrition_evaluator import NutritionEvaluator
from RUFAS.biophysical.animal.nutrients.nutrition_supply_calculator import NutritionSupplyCalculator
from RUFAS.biophysical.animal.ration.ration_optimizer import RationOptimizer
from scipy.optimize import OptimizeResult


def native_round(problem, vector):
    result = OptimizeResult(x=vector)
    return RationOptimizer.make_ration_from_solution(problem.config.feeds_used, result)


def replay_nutrition(problem, ration, state):
    """Replicate the native aggregation on the captured animals at application time."""
    config = problem.config

    class Supply(NutritionSupplyCalculator):
        nutrient_standard = config.nutrient_standard

    supplies = [
        Supply.calculate_nutrient_supply(
            config.feeds_used, ration, animal["body_weight"], animal["enteric_methane"], animal["urinary_nitrogen"],
        )
        for animal in state
    ]
    average = reduce(
        lambda left, right: left + right, supplies, NutritionSupply.make_empty_nutrition_supply(),
    ) / len(supplies)
    approved, evaluation = NutritionEvaluator.evaluate_nutrition_supply(
        config.animal_requirements, average, config.animal_combination is AnimalCombination.LAC_COW,
    )
    return {"approved": approved, "evaluation": asdict(evaluation), "supply": asdict(average)}
