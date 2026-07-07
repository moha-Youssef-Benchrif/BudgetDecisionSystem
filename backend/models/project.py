"""
Modèle représentant un projet d'investissement.

Chaque projet possède :

- un identifiant unique ;
- un nom ;
- une approche (A, B, C...) ;
- un coût ;
- une marge attendue ;
- un niveau de risque.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Project:
    """
    Représente un projet du portefeuille.
    """

    project_id: str
    name: str
    approach: str

    # Budget nécessaire
    cost: float

    # Gain attendu
    margin: float

    # Niveau de risque
    risk: float

    @property
    def profitability(self) -> float:
        """
        Retourne la rentabilité du projet.

        Returns
        -------
        float
            Ratio marge / coût.
        """

        if self.cost <= 0:
            return 0.0

        return self.margin / self.cost

    def to_dict(self) -> dict[str, object]:
        """
        Convertit le projet en dictionnaire.

        Returns
        -------
        dict[str, object]
        """

        return {
            "project_id": self.project_id,
            "name": self.name,
            "approach": self.approach,
            "cost": self.cost,
            "margin": self.margin,
            "risk": self.risk,
        }

    def __repr__(self) -> str:
        return (
            f"Project("
            f"id='{self.project_id}', "
            f"name='{self.name}', "
            f"approach='{self.approach}', "
            f"cost={self.cost}, "
            f"margin={self.margin}, "
            f"risk={self.risk})"
        )