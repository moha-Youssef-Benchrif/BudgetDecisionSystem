"""
Objet utilisé par les algorithmes d'optimisation.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Item:
    """
    Élément manipulé par les algorithmes d'optimisation.

    Attributes
    ----------
    id : str
        Identifiant unique de l'élément.

    weight : float
        Coût ou budget requis.

    value : float
        Valeur apportée (marge, bénéfice, score...).
    """

    id: str
    weight: float
    value: float

    @property
    def ratio(self) -> float:
        """
        Retourne le ratio valeur / coût.

        Utilisé principalement par l'algorithme glouton.
        """

        if self.weight <= 0:
            return 0.0

        return self.value / self.weight

    def __repr__(self) -> str:
        return (
            f"Item(id='{self.id}', "
            f"weight={self.weight}, "
            f"value={self.value})"
        )