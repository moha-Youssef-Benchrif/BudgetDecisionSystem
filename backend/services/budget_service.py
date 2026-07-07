"""
Service métier responsable de l'optimisation d'un portefeuille de projets.

Responsabilités
---------------
- Validation des données
- Conversion Project -> Item
- Choix de l'algorithme
- Exécution de l'optimisation

Ce service ne contient aucun algorithme.
"""

from __future__ import annotations

import logging

from backend.models.portfolio import Portfolio
from backend.optimizers.exceptions import InvalidInputError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult
from backend.optimizers.optimizer_factory import OptimizerFactory
from backend.validators.project_validator import ProjectValidator

logger = logging.getLogger(__name__)


class BudgetService:
    """
    Service principal d'optimisation budgétaire.
    """

    @staticmethod
    def optimize_portfolio(
        portfolio: Portfolio,
        budget: float,
        optimizer_name: str = "knapsack",
        **kwargs,
    ) -> OptimizationResult:
        """
        Optimise un portefeuille de projets.

        Parameters
        ----------
        portfolio : Portfolio
            Portefeuille à optimiser.

        budget : float
            Budget maximal disponible.

        optimizer_name : str
            Nom de l'algorithme d'optimisation.

        **kwargs
            Paramètres supplémentaires transmis à l'optimiseur.

        Returns
        -------
        OptimizationResult
            Résultat de l'optimisation.
        """

        # -------------------------------------------------
        # Validation
        # -------------------------------------------------

        if portfolio is None:
            raise InvalidInputError(
                "Le portefeuille ne peut pas être None."
            )

        if not isinstance(portfolio, Portfolio):
            raise InvalidInputError(
                "portfolio doit être une instance de Portfolio."
            )

        if not isinstance(budget, (int, float)):
            raise InvalidInputError(
                "Le budget doit être un nombre."
            )

        if budget < 0:
            raise InvalidInputError(
                "Le budget doit être positif ou nul."
            )

        if not isinstance(optimizer_name, str):
            raise InvalidInputError(
                "Le nom de l'optimiseur doit être une chaîne de caractères."
            )

        optimizer_name = optimizer_name.strip().lower()

        if not optimizer_name:
            raise InvalidInputError(
                "Le nom de l'optimiseur est obligatoire."
            )

        ProjectValidator.validate_portfolio(portfolio)

        projects = portfolio.projects

        logger.info(
            "Optimisation démarrée | Algorithme=%s | Budget=%s | Nb projets=%d",
            optimizer_name,
            budget,
            len(projects),
        )

        # -------------------------------------------------
        # Conversion Project -> Item
        # -------------------------------------------------

        items = [
            Item(
                id=project.project_id,
                weight=project.cost,
                value=project.margin,
            )
            for project in projects
        ]

        # -------------------------------------------------
        # Création de l'optimiseur
        # -------------------------------------------------

        optimizer = OptimizerFactory.create(
            optimizer_name,
            **kwargs,
        )

        # -------------------------------------------------
        # Optimisation
        # -------------------------------------------------

        result = optimizer.optimize(
            items=items,
            capacity=budget,
            **kwargs,
        )

        # -------------------------------------------------
        # Enrichissement du résultat
        # -------------------------------------------------

        if result.algorithm is None:
            result.algorithm = optimizer_name

        if result.metadata is None:
            result.metadata = {}

        result.metadata.setdefault("budget", budget)
        result.metadata.setdefault("project_count", len(projects))
        result.metadata.setdefault("selected_count", len(result.selected_items))

        logger.info(
            "Optimisation terminée | Algorithme=%s | Projets retenus=%d | "
            "Valeur totale=%s | Budget utilisé=%s",
            result.algorithm,
            len(result.selected_items),
            result.total_value,
            result.total_weight,
        )

        return result