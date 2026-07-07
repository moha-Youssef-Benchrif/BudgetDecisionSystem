"""
Contrat commun à tous les optimiseurs.

Chaque algorithme (Knapsack, Greedy, Pareto, Monte Carlo, etc.)
doit hériter de cette classe et implémenter la méthode `optimize`.

Cette abstraction permet de remplacer un algorithme par un autre
sans modifier le reste de l'application.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult


class BaseOptimizer(ABC):
    """
    Classe abstraite représentant un optimiseur.

    Tous les optimiseurs doivent hériter de cette classe
    et implémenter la méthode `optimize`.
    """

    #: Nom de l'algorithme
    name: str = "base"

    @abstractmethod
    def optimize(
        self,
        items: list[Item],
        capacity: float,
        **constraints,
    ) -> OptimizationResult:
        """
        Exécute l'optimisation.

        Parameters
        ----------
        items : list[Item]
            Liste des éléments à optimiser.

        capacity : float
            Capacité maximale (budget disponible).

        **constraints
            Contraintes supplémentaires propres à l'algorithme.

        Returns
        -------
        OptimizationResult
            Résultat complet de l'optimisation contenant :
            - les éléments sélectionnés ;
            - la valeur totale obtenue ;
            - le poids total utilisé.
        """
        raise NotImplementedError(
            "Les classes dérivées doivent implémenter "
            "la méthode 'optimize'."
        )