"""
Factory responsable de la création des optimiseurs.

Cette classe centralise l'instanciation des différents algorithmes
d'optimisation (Knapsack, Greedy, Pareto, Monte Carlo, etc.).

Elle permet au BudgetService de rester totalement indépendant
des implémentations concrètes des optimiseurs.

Architecture utilisée :

BudgetService
      │
      ▼
OptimizerFactory
      │
      ▼
BaseOptimizer
   ▲        ▲         ▲             ▲
   │        │         │             │
Knapsack  Greedy   Pareto   MonteCarlo
"""

from __future__ import annotations

from typing import Type

from backend.optimizers.algorithms.greedy import GreedyOptimizer
from backend.optimizers.algorithms.knapsack import KnapsackOptimizer
from backend.optimizers.algorithms.monte_carlo import MonteCarloOptimizer
from backend.optimizers.algorithms.pareto import ParetoOptimizer
from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError


class OptimizerFactory:
    """
    Factory permettant de créer dynamiquement
    un optimiseur à partir de son nom.
    """

    _OPTIMIZERS: dict[str, Type[BaseOptimizer]] = {
        "greedy": GreedyOptimizer,
        "knapsack": KnapsackOptimizer,
        "pareto": ParetoOptimizer,
        "monte_carlo": MonteCarloOptimizer,
    }

    @classmethod
    def create(
        cls,
        optimizer_name: str,
        **kwargs,
    ) -> BaseOptimizer:
        """
        Crée une instance d'un optimiseur.

        Parameters
        ----------
        optimizer_name : str
            Nom de l'algorithme.

        **kwargs
            Paramètres transmis au constructeur.

        Returns
        -------
        BaseOptimizer
            Instance de l'optimiseur demandé.

        Raises
        ------
        InvalidInputError
            Si le nom est invalide ou inconnu.
        """

        if not isinstance(optimizer_name, str):
            raise InvalidInputError(
                "Le nom de l'optimiseur doit être une chaîne de caractères."
            )

        normalized_name = optimizer_name.strip().lower()

        if not normalized_name:
            raise InvalidInputError(
                "Le nom de l'optimiseur est obligatoire."
            )

        optimizer_class = cls._OPTIMIZERS.get(normalized_name)

        if optimizer_class is None:
            available = ", ".join(sorted(cls._OPTIMIZERS.keys()))
            raise InvalidInputError(
                f"Optimiseur inconnu : '{optimizer_name}'. "
                f"Optimiseurs disponibles : {available}."
            )

        return optimizer_class(**kwargs)

    @classmethod
    def register(
        cls,
        name: str,
        optimizer_class: Type[BaseOptimizer],
    ) -> None:
        """
        Enregistre dynamiquement un nouvel optimiseur.

        Parameters
        ----------
        name : str
            Nom de l'optimiseur à enregistrer.

        optimizer_class : Type[BaseOptimizer]
            Classe de l'optimiseur.

        Raises
        ------
        InvalidInputError
            Si le nom est invalide.
        TypeError
            Si la classe n'hérite pas de BaseOptimizer.
        """

        if not isinstance(name, str):
            raise InvalidInputError(
                "Le nom de l'optimiseur doit être une chaîne de caractères."
            )

        normalized_name = name.strip().lower()

        if not normalized_name:
            raise InvalidInputError(
                "Le nom de l'optimiseur est obligatoire."
            )

        if not isinstance(optimizer_class, type) or not issubclass(
            optimizer_class,
            BaseOptimizer,
        ):
            raise TypeError(
                "optimizer_class doit hériter de BaseOptimizer."
            )

        cls._OPTIMIZERS[normalized_name] = optimizer_class

    @classmethod
    def available_optimizers(cls) -> list[str]:
        """
        Retourne la liste des optimiseurs disponibles.
        """
        return sorted(cls._OPTIMIZERS.keys())