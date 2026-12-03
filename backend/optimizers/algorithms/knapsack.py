"""Exact sparse 0/1 knapsack optimizer."""

from __future__ import annotations

from dataclasses import dataclass

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError, ProblemTooLargeError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


@dataclass(frozen=True)
class _State:
    weight: float
    value: float
    indices: tuple[int, ...]


class KnapsackOptimizer(BaseOptimizer):
    """Exact knapsack using a sparse non-dominated state frontier."""

    name = "knapsack"
    DEFAULT_MAX_STATES = 200_000

    def optimize(
        self,
        items: list[Item],
        capacity: float,
        **constraints,
    ) -> OptimizationResult:
        self._validate(items, capacity)
        if not items or capacity <= 0:
            return OptimizationResult(algorithm=self.name)

        max_states = int(constraints.get("max_states", self.DEFAULT_MAX_STATES))
        if max_states <= 0:
            raise InvalidInputError("`max_states` doit être strictement positif.")

        states: list[_State] = [_State(0.0, 0.0, ())]
        generated_states = 1

        for index, item in enumerate(items):
            additions = [
                _State(
                    weight=state.weight + item.weight,
                    value=state.value + item.value,
                    indices=state.indices + (index,),
                )
                for state in states
                if state.weight + item.weight <= capacity + 1e-9
            ]
            generated_states += len(additions)
            states = self._prune(states + additions)

            if len(states) > max_states:
                raise ProblemTooLargeError(
                    "Le front d'états du Knapsack est trop volumineux "
                    f"({len(states):,} états, limite {max_states:,}). "
                    "Utilisez Greedy ou réduisez le nombre de projets."
                )

        best = max(states, key=lambda state: (state.value, -state.weight))
        selected_items = [items[index] for index in best.indices]

        return OptimizationResult(
            selected_items=selected_items,
            total_value=sum(item.value for item in selected_items),
            total_weight=sum(item.weight for item in selected_items),
            algorithm=self.name,
            metadata={
                "frontier_states": len(states),
                "generated_states": generated_states,
                "is_exact": True,
            },
        )

    @staticmethod
    def _prune(states: list[_State]) -> list[_State]:
        """Remove cost/value dominated states."""
        ordered = sorted(states, key=lambda state: (state.weight, -state.value))
        frontier: list[_State] = []
        best_value = float("-inf")

        for state in ordered:
            if state.value > best_value + 1e-9:
                frontier.append(state)
                best_value = state.value

        return frontier

    @staticmethod
    def _validate(items: list[Item], capacity: float) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, (int, float)):
            raise InvalidInputError("`capacity` doit être un nombre.")
        if capacity < 0:
            raise InvalidInputError("`capacity` doit être positive ou nulle.")
        for item in items:
            if not isinstance(item, Item):
                raise InvalidInputError("Tous les éléments doivent être des Item.")
            if item.weight < 0 or item.value < 0:
                raise InvalidInputError(
                    f"Item '{item.id}' possède un poids ou une valeur négative."
                )
