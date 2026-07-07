"""
Optimiseur Monte Carlo pour la sélection de projets.

L'algorithme génère aléatoirement un grand nombre de portefeuilles
respectant la contrainte budgétaire, puis conserve la meilleure
solution trouvée selon la valeur totale maximale.

Le résultat retourne :
- la meilleure solution trouvée ;
- des statistiques de simulation dans metadata.
"""

from __future__ import annotations

import random
from typing import Any

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


class MonteCarloOptimizer(BaseOptimizer):
    """
    Optimiseur basé sur une simulation Monte Carlo.
    """

    name = "monte_carlo"

    def optimize(
        self,
        items: list[Item],
        capacity: float,
        **constraints,
    ) -> OptimizationResult:
        """
        Lance une simulation Monte Carlo pour trouver un portefeuille
        performant sous contrainte de budget.

        Parameters
        ----------
        items : list[Item]
            Liste des projets disponibles.

        capacity : float
            Budget maximal autorisé.

        **constraints
            Paramètres optionnels :
            - iterations : int
                Nombre de simulations à exécuter.
            - seed : int | None
                Graine aléatoire pour reproductibilité.

        Returns
        -------
        OptimizationResult
            Résultat contenant la meilleure solution trouvée et
            les statistiques de simulation.
        """
        self._validate_inputs(items, capacity)

        if not items:
            return OptimizationResult(algorithm=self.name)

        iterations = constraints.get("iterations", 5000)
        seed = constraints.get("seed")

        if not isinstance(iterations, int):
            raise InvalidInputError(
                "`iterations` doit être un entier."
            )

        if iterations <= 0:
            raise InvalidInputError(
                "`iterations` doit être strictement positif."
            )

        if seed is not None and not isinstance(seed, int):
            raise InvalidInputError(
                "`seed` doit être un entier ou None."
            )

        rng = random.Random(seed)

        best_items: list[Item] = []
        best_value = 0.0
        best_weight = 0.0

        simulated_values: list[float] = []
        simulated_weights: list[float] = []
        feasible_count = 0

        for _ in range(iterations):
            solution = self._generate_random_solution(
                items=items,
                capacity=capacity,
                rng=rng,
            )

            total_value = solution["total_value"]
            total_weight = solution["total_weight"]
            selected_items = solution["selected_items"]

            simulated_values.append(total_value)
            simulated_weights.append(total_weight)

            if selected_items:
                feasible_count += 1

            if self._is_better_solution(
                candidate_value=total_value,
                candidate_weight=total_weight,
                best_value=best_value,
                best_weight=best_weight,
            ):
                best_items = selected_items
                best_value = total_value
                best_weight = total_weight

        metadata = self._build_metadata(
            iterations=iterations,
            feasible_count=feasible_count,
            simulated_values=simulated_values,
            simulated_weights=simulated_weights,
        )

        return OptimizationResult(
            selected_items=best_items,
            total_value=best_value,
            total_weight=best_weight,
            algorithm=self.name,
            metadata=metadata,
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

    def _generate_random_solution(
        self,
        items: list[Item],
        capacity: float,
        rng: random.Random,
    ) -> dict[str, Any]:
        """
        Génère une solution aléatoire respectant le budget.

        La logique utilisée est la suivante :
        - on mélange les projets ;
        - on parcourt la liste ;
        - pour chaque projet, on décide aléatoirement de l'ajouter ;
        - on ne dépasse jamais le budget.
        """
        shuffled_items = items[:]
        rng.shuffle(shuffled_items)

        selected_items: list[Item] = []
        total_value = 0.0
        total_weight = 0.0

        for item in shuffled_items:
            should_select = rng.choice([True, False])

            if not should_select:
                continue

            if total_weight + item.weight > capacity:
                continue

            selected_items.append(item)
            total_weight += item.weight
            total_value += item.value

        return {
            "selected_items": selected_items,
            "total_value": total_value,
            "total_weight": total_weight,
        }

    def _is_better_solution(
        self,
        candidate_value: float,
        candidate_weight: float,
        best_value: float,
        best_weight: float,
    ) -> bool:
        """
        Détermine si une solution candidate est meilleure
        que la meilleure solution courante.

        Critères :
        1. valeur totale plus élevée ;
        2. à valeur égale, poids total plus faible.
        """
        if candidate_value > best_value:
            return True

        if candidate_value == best_value and candidate_weight < best_weight:
            return True

        return False

    def _build_metadata(
        self,
        iterations: int,
        feasible_count: int,
        simulated_values: list[float],
        simulated_weights: list[float],
    ) -> dict[str, Any]:
        """
        Construit les statistiques de simulation.
        """
        if simulated_values:
            best_simulated_value = max(simulated_values)
            average_value = sum(simulated_values) / len(simulated_values)
        else:
            best_simulated_value = 0.0
            average_value = 0.0

        if simulated_weights:
            average_weight = sum(simulated_weights) / len(simulated_weights)
        else:
            average_weight = 0.0

        return {
            "iterations": iterations,
            "feasible_count": feasible_count,
            "feasible_ratio": (
                feasible_count / iterations if iterations > 0 else 0.0
            ),
            "best_simulated_value": best_simulated_value,
            "average_value": average_value,
            "average_weight": average_weight,
            "simulated_values": simulated_values,
            "simulated_weights": simulated_weights,
        }