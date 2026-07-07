"""
Objet représentant le résultat d'une optimisation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from backend.optimizers.item import Item


@dataclass(slots=True)
class OptimizationResult:
    """
    Résultat retourné par un optimiseur.

    Attributes
    ----------
    selected_items : list[Item]
        Liste des éléments sélectionnés pour la solution principale.

    total_value : float
        Valeur totale de la solution principale.

    total_weight : float
        Coût / poids total de la solution principale.

    algorithm : str | None
        Nom de l'algorithme ayant produit ce résultat.

    pareto_front : list[dict[str, Any]]
        Front de Pareto complet, si disponible.
        Chaque élément peut contenir par exemple :
        {
            "selected_items": [...],
            "total_value": 1234.0,
            "total_weight": 450.0
        }

    metadata : dict[str, Any]
        Informations additionnelles :
        statistiques, simulations Monte Carlo, indicateurs, etc.
    """

    selected_items: list[Item] = field(default_factory=list)
    total_value: float = 0.0
    total_weight: float = 0.0
    algorithm: str | None = None
    pareto_front: list[dict[str, Any]] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def total_items(self) -> int:
        """
        Retourne le nombre d'éléments sélectionnés.
        """
        return len(self.selected_items)

    @property
    def is_empty(self) -> bool:
        """
        Indique si le résultat est vide.
        """
        return not self.selected_items

    def to_dict(self) -> dict[str, Any]:
        """
        Convertit le résultat en dictionnaire sérialisable.
        """
        return {
            "algorithm": self.algorithm,
            "selected_items": [
                {
                    "id": item.id,
                    "value": item.value,
                    "weight": item.weight,
                    "ratio": item.ratio,
                }
                for item in self.selected_items
            ],
            "total_items": self.total_items,
            "total_value": self.total_value,
            "total_weight": self.total_weight,
            "pareto_front": self.pareto_front,
            "metadata": self.metadata,
        }