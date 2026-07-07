"""
Validation des projets et des portefeuilles.

Ce module garantit que les données envoyées aux optimiseurs
sont cohérentes avant toute optimisation.
"""

from __future__ import annotations

from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.optimizers.exceptions import InvalidInputError


class ProjectValidator:
    """
    Validation des objets métier.
    """

    @staticmethod
    def validate_project(project: Project) -> None:
        """
        Vérifie qu'un projet est valide.
        """

        if project is None:
            raise InvalidInputError(
                "Le projet ne peut pas être None."
            )

        if not isinstance(project, Project):
            raise InvalidInputError(
                "L'objet fourni doit être un Project."
            )

        if (
            not isinstance(project.project_id, str)
            or not project.project_id.strip()
        ):
            raise InvalidInputError(
                "project_id est obligatoire."
            )

        if (
            not isinstance(project.name, str)
            or not project.name.strip()
        ):
            raise InvalidInputError(
                "Le nom du projet est obligatoire."
            )

        if (
            not isinstance(project.approach, str)
            or not project.approach.strip()
        ):
            raise InvalidInputError(
                "L'approche du projet est obligatoire."
            )

        if not isinstance(project.cost, (int, float)):
            raise InvalidInputError(
                "Le coût du projet doit être un nombre."
            )

        if not isinstance(project.margin, (int, float)):
            raise InvalidInputError(
                "La marge du projet doit être un nombre."
            )

        if not isinstance(project.risk, (int, float)):
            raise InvalidInputError(
                "Le risque du projet doit être un nombre."
            )

        if project.cost < 0:
            raise InvalidInputError(
                "Le coût du projet doit être positif ou nul."
            )

        if project.margin < 0:
            raise InvalidInputError(
                "La marge du projet doit être positive ou nulle."
            )

        if project.risk < 0:
            raise InvalidInputError(
                "Le risque doit être positif ou nul."
            )

        if project.risk > 100:
            raise InvalidInputError(
                "Le risque doit être compris entre 0 et 100."
            )

    @classmethod
    def validate_portfolio(
        cls,
        portfolio: Portfolio,
    ) -> None:
        """
        Vérifie qu'un portefeuille est valide.
        """

        if portfolio is None:
            raise InvalidInputError(
                "Le portefeuille ne peut pas être None."
            )

        if not isinstance(portfolio, Portfolio):
            raise InvalidInputError(
                "L'objet fourni doit être un Portfolio."
            )

        if not isinstance(portfolio.projects, list):
            raise InvalidInputError(
                "portfolio.projects doit être une liste."
            )

        ids: set[str] = set()

        for project in portfolio.projects:
            cls.validate_project(project)

            normalized_id = project.project_id.strip()

            if normalized_id in ids:
                raise InvalidInputError(
                    f"Identifiant dupliqué : {project.project_id}"
                )

            ids.add(normalized_id)