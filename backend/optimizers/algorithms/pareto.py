"""Three-objective Pareto optimizer: margin, risk and cost."""

from __future__ import annotations

from dataclasses import dataclass

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError, ProblemTooLargeError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


@dataclass(frozen=True)
class _State:
    weight: float
    margin: float
    risk: float
    indices: tuple[int, ...]


class ParetoOptimizer(BaseOptimizer):
    """Build a non-dominated portfolio frontier incrementally."""

    name = "pareto"
    DEFAULT_MAX_STATES = 75_000

    def optimize(
        self,
        items: list[Item],
        capacity: float,
        **constraints,
    ) -> OptimizationResult:
        self._validate(items, capacity)
        if not items:
            return OptimizationResult(algorithm=self.name)

        max_states = int(constraints.get("max_states", self.DEFAULT_MAX_STATES))
        states: list[_State] = [_State(0.0, 0.0, 0.0, ())]
        generated_states = 1

        for index, item in enumerate(items):
            additions = [
                _State(
                    weight=state.weight + item.weight,
                    margin=state.margin + (item.raw_value or item.value),
                    risk=state.risk + item.risk,
                    indices=state.indices + (index,),
                )
                for state in states
                if state.weight + item.weight <= capacity + 1e-9
            ]
            generated_states += len(additions)
            states = self._pareto_prune(states + additions)

            if len(states) > max_states:
                raise ProblemTooLargeError(
                    "Le front de Pareto dépasse la limite de calcul "
                    f"({len(states):,} états, limite {max_states:,})."
                )

        non_empty = [state for state in states if state.indices]
        if not non_empty:
            return OptimizationResult(
                algorithm=self.name,
                metadata={"pareto_count": 0, "generated_states": generated_states},
            )

        front = [
            {
                "selected_items": [items[index] for index in state.indices],
                "total_value": state.margin,
                "total_weight": state.weight,
                "total_risk": state.risk,
                "average_risk": state.risk / len(state.indices),
            }
            for state in sorted(non_empty, key=lambda s: (s.weight, s.risk, -s.margin))
        ]

        best = max(
            non_empty,
            key=lambda state: (
                state.margin,
                -state.risk,
                -state.weight,
            ),
        )
        selected_items = [items[index] for index in best.indices]

        return OptimizationResult(
            selected_items=selected_items,
            total_value=sum(item.value for item in selected_items),
            total_weight=sum(item.weight for item in selected_items),
            algorithm=self.name,
            pareto_front=front,
            metadata={
                "pareto_count": len(front),
                "generated_states": generated_states,
                "objectives": ["maximize_margin", "minimize_risk", "minimize_cost"],
            },
        )

    @classmethod
    def _pareto_prune(cls, states: list[_State]) -> list[_State]:
        unique: dict[tuple[float, float, float], _State] = {}
        for state in states:
            key = (
                round(state.weight, 8),
                round(state.margin, 8),
                round(state.risk, 8),
            )
            unique.setdefault(key, state)

        candidates = list(unique.values())
        frontier: list[_State] = []
        for candidate in candidates:
            if any(
                other is not candidate and cls._dominates(other, candidate)
                for other in candidates
            ):
                continue
            frontier.append(candidate)
        return frontier

    @staticmethod
    def _dominates(a: _State, b: _State) -> bool:
        no_worse = (
            a.weight <= b.weight + 1e-9
            and a.margin >= b.margin - 1e-9
            and a.risk <= b.risk + 1e-9
        )
        strictly_better = (
            a.weight < b.weight - 1e-9
            or a.margin > b.margin + 1e-9
            or a.risk < b.risk - 1e-9
        )
        return no_worse and strictly_better

    @staticmethod
    def _validate(items: list[Item], capacity: float) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, (int, float)):
            raise InvalidInputError("`capacity` doit être un nombre.")
        if capacity < 0:
            raise InvalidInputError("`capacity` doit être positive ou nulle.")
        for item in items:
            if not isinstance(item, Item):
                raise InvalidInputError("Tous les éléments doivent être des Item.")
            if item.weight < 0 or item.value < 0 or item.risk < 0:
                raise InvalidInputError(f"Item invalide : {item.id}.")
