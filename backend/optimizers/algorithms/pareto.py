"""
Optimiseur basé sur le front de Pareto.

Cet optimiseur génère les combinaisons de projets respectant le budget,
supprime les solutions dominées, puis retourne :

- une solution principale compatible avec l'architecture actuelle ;
- le front de Pareto complet dans OptimizationResult.pareto_front.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


class ParetoOptimizer(BaseOptimizer):
    """
    Optimiseur utilisant le principe de Pareto.

    Une solution A domine une solution B si :
    - son coût est inférieur ou égal ;
    - sa valeur est supérieure ou égale ;
    - et au moins une de ces deux inégalités est stricte.
    """

    name = "pareto"

    def optimize(
        self,
        items: list[Item],
        capacity: float,
        **constraints,
    ) -> OptimizationResult:
        """
        Calcule le front de Pareto des portefeuilles respectant le budget.
        """
        self._validate_inputs(items, capacity)

        if not items:
            return OptimizationResult(algorithm=self.name)

        feasible_solutions = self._generate_feasible_solutions(items, capacity)

        if not feasible_solutions:
            return OptimizationResult(
                algorithm=self.name,
                metadata={
                    "generated_solutions": 0,
                    "pareto_count": 0,
                },
            )

        pareto_front = self._compute_pareto_front(feasible_solutions)

        best_solution = max(
            pareto_front,
            key=lambda solution: (
                solution["total_value"],
                -solution["total_weight"],
            ),
        )

        return OptimizationResult(
            selected_items=best_solution["selected_items"],
            total_value=best_solution["total_value"],
            total_weight=best_solution["total_weight"],
            algorithm=self.name,
            pareto_front=pareto_front,
            metadata={
                "generated_solutions": len(feasible_solutions),
                "pareto_count": len(pareto_front),
            },
        )

    def _validate_inputs(
        self,
        items: list[Item],
        capacity: float,
    ) -> None:
        """
        Valide les données d'entrée.
        """
        if not isinstance(capacity, (int, float)):
            raise InvalidInputError("`capacity` doit être un nombre.")

        if capacity < 0:
            raise InvalidInputError("`capacity` doit être positive ou nulle.")

        for item in items:
            if not isinstance(item, Item):
                raise InvalidInputError(
                    "Tous les éléments doivent être des instances de Item."
                )

            if item.weight < 0:
                raise InvalidInputError(
                    f"Item '{item.id}' possède un poids négatif."
                )

            if item.value < 0:
                raise InvalidInputError(
                    f"Item '{item.id}' possède une valeur négative."
                )

    def _generate_feasible_solutions(
        self,
        items: list[Item],
        capacity: float,
    ) -> list[dict[str, Any]]:
        """
        Génère toutes les combinaisons respectant le budget.
        """
        solutions: list[dict[str, Any]] = []

        for r in range(1, len(items) + 1):
            for combo in combinations(items, r):
                total_weight = sum(item.weight for item in combo)
                if total_weight > capacity:
                    continue

                total_value = sum(item.value for item in combo)

                solutions.append(
                    {
                        "selected_items": list(combo),
                        "total_value": total_value,
                        "total_weight": total_weight,
                    }
                )

        return solutions

    def _compute_pareto_front(
        self,
        solutions: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Supprime les solutions dominées et retourne le front de Pareto.
        """
        pareto_front: list[dict[str, Any]] = []

        for candidate in solutions:
            dominated = False

            for other in solutions:
                if other is candidate:
                    continue

                if self._dominates(other, candidate):
                    dominated = True
                    break

            if not dominated:
                pareto_front.append(candidate)

        pareto_front.sort(
            key=lambda solution: (
                solution["total_weight"],
                -solution["total_value"],
            )
        )

        return pareto_front

    @staticmethod
    def _dominates(
        solution_a: dict[str, Any],
        solution_b: dict[str, Any],
    ) -> bool:
        """
        Détermine si solution_a domine solution_b.
        """
        better_or_equal_weight = (
            solution_a["total_weight"] <= solution_b["total_weight"]
        )
        better_or_equal_value = (
            solution_a["total_value"] >= solution_b["total_value"]
        )

        strictly_better = (
            solution_a["total_weight"] < solution_b["total_weight"]
            or solution_a["total_value"] > solution_b["total_value"]
        )

        return (
            better_or_equal_weight
            and better_or_equal_value
            and strictly_better
        )