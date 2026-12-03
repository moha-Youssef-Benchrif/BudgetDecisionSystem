"""Validation rules for projects and portfolios."""

from __future__ import annotations

import math

from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.optimizers.exceptions import InvalidInputError


class ProjectValidator:
    """Centralized validation for domain inputs."""

    @staticmethod
    def _validate_number(value: object, label: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InvalidInputError(f"{label} doit être un nombre.")
        numeric = float(value)
        if not math.isfinite(numeric):
            raise InvalidInputError(f"{label} doit être fini.")
        return numeric

    @classmethod
    def validate_project(cls, project: Project) -> None:
        if not isinstance(project, Project):
            raise InvalidInputError("L'objet fourni doit être un Project.")
        if not project.project_id.strip():
            raise InvalidInputError("project_id est obligatoire.")
        if not project.name.strip():
            raise InvalidInputError("Le nom du projet est obligatoire.")
        if not project.approach.strip():
            raise InvalidInputError("L'approche du projet est obligatoire.")

        cost = cls._validate_number(project.cost, "Le coût")
        margin = cls._validate_number(project.margin, "La marge")
        risk = cls._validate_number(project.risk, "Le risque")
        load = cls._validate_number(
            project.operational_load,
            "La charge opérationnelle",
        )

        if cost < 0:
            raise InvalidInputError("Le coût doit être positif ou nul.")
        if margin < 0:
            raise InvalidInputError("La marge doit être positive ou nulle.")
        if not 0 <= risk <= 100:
            raise InvalidInputError("Le risque doit être compris entre 0 et 100.")
        if not 0 <= load <= 100:
            raise InvalidInputError(
                "La charge opérationnelle doit être comprise entre 0 et 100."
            )

    @classmethod
    def validate_portfolio(cls, portfolio: Portfolio) -> None:
        if not isinstance(portfolio, Portfolio):
            raise InvalidInputError("portfolio doit être une instance de Portfolio.")
        if not isinstance(portfolio.projects, list):
            raise InvalidInputError("portfolio.projects doit être une liste.")

        seen: set[str] = set()
        for project in portfolio.projects:
            cls.validate_project(project)
            normalized = project.project_id.strip().casefold()
            if normalized in seen:
                raise InvalidInputError(
                    f"Identifiant dupliqué : {project.project_id}"
                )
            seen.add(normalized)
