"""
Greedy Optimizer
================

Sélectionne les projets selon le meilleur ratio valeur / coût
jusqu'à épuisement du budget disponible.

Cet algorithme est très rapide (O(n log n)) mais ne garantit pas
la solution optimale comme le Knapsack.
"""

from __future__ import annotations

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


class GreedyOptimizer(BaseOptimizer):
    """
    Optimiseur glouton basé sur le ratio valeur / coût.
    """

    name = "greedy"

    def optimize(
        self,
        items: list[Item],
        capacity: float,
        **constraints,
    ) -> OptimizationResult:
        """
        Optimise le portefeuille à l'aide d'un algorithme glouton.

        Parameters
        ----------
        items : list[Item]
            Liste des éléments à optimiser.

        capacity : float
            Budget maximal.

        Returns
        -------
        OptimizationResult
            Résultat de l'optimisation.
        """

        if not items:
            return OptimizationResult(algorithm=self.name)

        if not isinstance(capacity, (int, float)):
            raise InvalidInputError(
                "`capacity` doit être un nombre."
            )

        if capacity < 0:
            raise InvalidInputError(
                "`capacity` doit être positive ou nulle."
            )

        for item in items:
            if not isinstance(item, Item):
                raise InvalidInputError(
                    "Tous les éléments doivent être des Item."
                )

            if item.weight < 0:
                raise InvalidInputError(
                    f"Item '{item.id}' possède un poids négatif."
                )

            if item.value < 0:
                raise InvalidInputError(
                    f"Item '{item.id}' possède une valeur négative."
                )

        sorted_items = sorted(
            items,
            key=lambda item: item.ratio,
            reverse=True,
        )

        selected_items: list[Item] = []
        total_weight = 0.0
        total_value = 0.0

        for item in sorted_items:
            if total_weight + item.weight <= capacity:
                selected_items.append(item)
                total_weight += item.weight
                total_value += item.value

        return OptimizationResult(
            selected_items=selected_items,
            total_value=total_value,
            total_weight=total_weight,
            algorithm=self.name,
        )