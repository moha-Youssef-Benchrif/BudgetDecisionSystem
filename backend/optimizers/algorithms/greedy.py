"""Fast greedy optimizer."""

from __future__ import annotations

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


class GreedyOptimizer(BaseOptimizer):
    """Select items by descending adjusted-value-to-cost ratio."""

    name = "greedy"

    def optimize(self, items: list[Item], capacity: float, **constraints) -> OptimizationResult:
        if isinstance(capacity, bool) or not isinstance(capacity, (int, float)):
            raise InvalidInputError("`capacity` doit être un nombre.")
        if capacity < 0:
            raise InvalidInputError("`capacity` doit être positive ou nulle.")
        for item in items:
            if not isinstance(item, Item) or item.weight < 0 or item.value < 0:
                raise InvalidInputError("Tous les éléments doivent être des Item valides.")

        ordered = sorted(
            items,
            key=lambda item: (item.ratio, item.value, -item.weight),
            reverse=True,
        )
        selected: list[Item] = []
        total_weight = 0.0

        for item in ordered:
            if total_weight + item.weight <= capacity + 1e-9:
                selected.append(item)
                total_weight += item.weight

        return OptimizationResult(
            selected_items=selected,
            total_value=sum(item.value for item in selected),
            total_weight=sum(item.weight for item in selected),
            algorithm=self.name,
            metadata={"is_exact": False, "complexity": "O(n log n)"},
        )
