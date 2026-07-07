"""
Modèle représentant un portefeuille de projets.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

from backend.models.project import Project


@dataclass(slots=True)
class Portfolio:
    """
    Représente un portefeuille de projets.
    """

    projects: list[Project] = field(default_factory=list)

    def add_project(
        self,
        project: Project,
    ) -> None:
        """
        Ajoute un projet au portefeuille.
        """

        self.projects.append(project)

    def remove_project(
        self,
        project_id: str,
    ) -> None:
        """
        Supprime un projet à partir de son identifiant.
        """

        self.projects = [
            project
            for project in self.projects
            if project.project_id != project_id
        ]

    def get_project(
        self,
        project_id: str,
    ) -> Project | None:
        """
        Recherche un projet par son identifiant.
        """

        for project in self.projects:
            if project.project_id == project_id:
                return project

        return None

    @property
    def total_cost(self) -> float:
        """
        Retourne le coût total du portefeuille.
        """

        return sum(
            project.cost
            for project in self.projects
        )

    @property
    def total_margin(self) -> float:
        """
        Retourne la marge totale du portefeuille.
        """

        return sum(
            project.margin
            for project in self.projects
        )

    @property
    def total_risk(self) -> float:
        """
        Retourne le risque total du portefeuille.
        """

        return sum(
            project.risk
            for project in self.projects
        )

    @property
    def average_risk(self) -> float:
        """
        Retourne le risque moyen.
        """

        if not self.projects:
            return 0.0

        return self.total_risk / len(self.projects)

    def clear(self) -> None:
        """
        Vide le portefeuille.
        """

        self.projects.clear()

    def __len__(self) -> int:
        """
        Retourne le nombre de projets.
        """

        return len(self.projects)

    def __iter__(self) -> Iterator[Project]:
        """
        Permet d'itérer sur les projets.
        """

        return iter(self.projects)

    def __repr__(self) -> str:
        return (
            f"Portfolio("
            f"projects={len(self.projects)}, "
            f"cost={self.total_cost:.2f}, "
            f"margin={self.total_margin:.2f})"
        )