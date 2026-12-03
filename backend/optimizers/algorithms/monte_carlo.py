"""Monte Carlo portfolio optimizer."""

from __future__ import annotations

import random

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


class MonteCarloOptimizer(BaseOptimizer):
    """Search random feasible portfolios with deterministic seeding support."""

    name = "monte_carlo"

    def optimize(self, items: list[Item], capacity: float, **constraints) -> OptimizationResult:
        self._validate(items, capacity)
        if not items:
            return OptimizationResult(algorithm=self.name)

        iterations = constraints.get("iterations", 3_000)
        seed = constraints.get("seed", 42)
        sample_limit = int(constraints.get("sample_limit", 4_000))

        if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations <= 0:
            raise InvalidInputError("`iterations` doit être un entier strictement positif.")
        if iterations > 100_000:
            raise InvalidInputError("`iterations` ne peut pas dépasser 100 000.")
        if seed is not None and not isinstance(seed, int):
            raise InvalidInputError("`seed` doit être un entier ou None.")

        rng = random.Random(seed)
        best_items: list[Item] = []
        best_value = 0.0
        best_weight = 0.0
        values: list[float] = []
        weights: list[float] = []
        stride = max(1, iterations // max(1, sample_limit))

        # Greedy baseline prevents a random run from returning an obviously weak result.
        baseline = sorted(items, key=lambda item: item.ratio, reverse=True)
        baseline_selected: list[Item] = []
        baseline_weight = 0.0
        for item in baseline:
            if baseline_weight + item.weight <= capacity + 1e-9:
                baseline_selected.append(item)
                baseline_weight += item.weight
        best_items = baseline_selected
        best_value = sum(item.value for item in best_items)
        best_weight = sum(item.weight for item in best_items)

        for iteration in range(iterations):
            shuffled = items[:]
            rng.shuffle(shuffled)
            selected: list[Item] = []
            total_weight = 0.0
            total_value = 0.0

            for item in shuffled:
                if rng.random() < 0.5 and total_weight + item.weight <= capacity + 1e-9:
                    selected.append(item)
                    total_weight += item.weight
                    total_value += item.value

            if iteration % stride == 0 and len(values) < sample_limit:
                values.append(total_value)
                weights.append(total_weight)

            if (total_value, -total_weight) > (best_value, -best_weight):
                best_items = selected
                best_value = total_value
                best_weight = total_weight

        return OptimizationResult(
            selected_items=best_items,
            total_value=best_value,
            total_weight=best_weight,
            algorithm=self.name,
            metadata={
                "iterations": iterations,
                "seed": seed,
                "sampled_iterations": len(values),
                "average_value": sum(values) / len(values) if values else 0.0,
                "average_weight": sum(weights) / len(weights) if weights else 0.0,
                "simulated_values": values,
                "simulated_weights": weights,
                "is_exact": False,
            },
        )

    @staticmethod
    def _validate(items: list[Item], capacity: float) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, (int, float)):
            raise InvalidInputError("`capacity` doit être un nombre.")
        if capacity < 0:
            raise InvalidInputError("`capacity` doit être positive ou nulle.")
        for item in items:
            if not isinstance(item, Item) or item.weight < 0 or item.value < 0:
                raise InvalidInputError("Tous les éléments doivent être des Item valides.")
