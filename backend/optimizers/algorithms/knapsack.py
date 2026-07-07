"""
Implémentation 0/1 Knapsack (programmation dynamique) du contrat
BaseOptimizer.

Ce module ne connaît que `Item` (poids/valeur) : il ignore totalement
le modèle métier `Project`. La conversion Project → Item est réalisée
par BudgetService.

Le logging est volontairement absent de cette couche.
Les erreurs sont remontées sous forme d'exceptions métier.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import (
    InvalidInputError,
    ProblemTooLargeError,
)
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


@dataclass(frozen=True)
class KnapsackConfig:
    """
    Configuration numérique du solveur Knapsack.
    """

    precision: int = 1

    def __post_init__(self) -> None:
        if self.precision <= 0:
            raise InvalidInputError(
                "`precision` doit être strictement positif."
            )


class KnapsackOptimizer(BaseOptimizer):
    """
    Optimiseur exact 0/1 Knapsack par programmation dynamique.
    """

    name = "knapsack"

    #: Nombre maximal de cellules de la table DP.
    MAX_DP_CELLS = 50_000_000

    def __init__(
        self,
        config: KnapsackConfig | None = None,
    ) -> None:
        self.config = config or KnapsackConfig()

    def optimize(
        self,
        items: list[Item],
        capacity: float,
        **constraints,
    ) -> OptimizationResult:
        """
        Résout le problème du sac à dos.

        Parameters
        ----------
        items : list[Item]
            Liste des éléments à optimiser.

        capacity : float
            Budget maximal.

        Returns
        -------
        OptimizationResult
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

        config = self._resolve_config(constraints)

        scaled_capacity = self._scale_capacity(
            capacity,
            config.precision,
        )

        weights = np.array(
            [
                self._scale_weight(
                    item.weight,
                    config.precision,
                )
                for item in items
            ],
            dtype=np.int64,
        )

        values = np.array(
            [item.value for item in items],
            dtype=np.float64,
        )

        self._guard_memory(
            len(items) * (scaled_capacity + 1)
        )

        selected_indices = self._solve_1d(
            len(items),
            scaled_capacity,
            weights,
            values,
        )

        selected_items = [
            items[index]
            for index in selected_indices
        ]

        return OptimizationResult(
            selected_items=selected_items,
            total_value=sum(
                item.value
                for item in selected_items
            ),
            total_weight=sum(
                item.weight
                for item in selected_items
            ),
            algorithm=self.name,
        )

    def _resolve_config(
        self,
        constraints: dict,
    ) -> KnapsackConfig:
        """
        Retourne la configuration effective.
        """

        if "precision" in constraints:
            return KnapsackConfig(
                precision=constraints["precision"]
            )

        return self.config

    @staticmethod
    def _scale_weight(
        value: float,
        precision: int,
    ) -> int:
        """
        Arrondit le poids vers le haut (ceil).

        Cette stratégie garantit de ne jamais sous-estimer
        le coût réel d'un élément.
        """

        return int(
            math.ceil(value * precision - 1e-9)
        )

    @staticmethod
    def _scale_capacity(
        value: float,
        precision: int,
    ) -> int:
        """
        Arrondit la capacité vers le bas (floor).

        Cette stratégie garantit de ne jamais surestimer
        la capacité réellement disponible.
        """

        return int(
            math.floor(value * precision + 1e-9)
        )

    @classmethod
    def _guard_memory(
        cls,
        n_cells: int,
    ) -> None:
        """
        Empêche une allocation mémoire excessive.
        """

        if n_cells > cls.MAX_DP_CELLS:
            raise ProblemTooLargeError(
                "Grille de programmation dynamique trop volumineuse "
                f"({n_cells / 1e6:.1f} M cellules, "
                f"limite {cls.MAX_DP_CELLS / 1e6:.0f} M). "
                "Réduisez la précision, le budget ou utilisez "
                "GreedyOptimizer."
            )

    @staticmethod
    def _solve_1d(
        n: int,
        capacity: int,
        weights: np.ndarray,
        values: np.ndarray,
    ) -> list[int]:
        """
        Résolution du problème par programmation dynamique 1D.

        En cas d'égalité de valeur, le premier élément rencontré
        est conservé.
        """

        if capacity < 0:
            return []

        dp = np.zeros(
            capacity + 1,
            dtype=np.float64,
        )

        keep = np.zeros(
            (n, capacity + 1),
            dtype=np.bool_,
        )

        for i in range(n):
            weight = int(weights[i])
            value = values[i]

            if weight > capacity:
                continue

            for budget in range(
                capacity,
                weight - 1,
                -1,
            ):
                candidate = dp[budget - weight] + value

                if candidate > dp[budget]:
                    dp[budget] = candidate
                    keep[i, budget] = True

        selected_indices: list[int] = []
        budget = capacity

        for i in range(
            n - 1,
            -1,
            -1,
        ):
            if keep[i, budget]:
                selected_indices.append(i)
                budget -= int(weights[i])

        selected_indices.reverse()
        return selected_indices