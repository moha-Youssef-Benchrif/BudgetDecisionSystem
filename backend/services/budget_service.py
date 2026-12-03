"""Application service coordinating portfolio optimization."""

from __future__ import annotations

import math

from backend.models.portfolio import Portfolio
from backend.optimizers.exceptions import InvalidInputError, ProblemTooLargeError
from backend.optimizers.item import Item
from backend.optimizers.optimization_result import OptimizationResult
from backend.optimizers.optimizer_factory import OptimizerFactory
from backend.validators.project_validator import ProjectValidator


class BudgetService:
    """Validate, transform and optimize a project portfolio."""

    @staticmethod
    def optimize_portfolio(
        portfolio: Portfolio,
        budget: float,
        optimizer_name: str = "knapsack",
        *,
        risk_aversion: float = 0.0,
        fallback_to_greedy: bool = True,
        **kwargs,
    ) -> OptimizationResult:
        ProjectValidator.validate_portfolio(portfolio)

        if isinstance(budget, bool) or not isinstance(budget, (int, float)):
            raise InvalidInputError("Le budget doit être un nombre.")
        budget = float(budget)
        if not math.isfinite(budget) or budget < 0:
            raise InvalidInputError("Le budget doit être positif, nul et fini.")

        if isinstance(risk_aversion, bool) or not isinstance(
            risk_aversion,
            (int, float),
        ):
            raise InvalidInputError("risk_aversion doit être un nombre.")
        risk_aversion = float(risk_aversion)
        if not 0 <= risk_aversion <= 1:
            raise InvalidInputError("risk_aversion doit être compris entre 0 et 1.")

        items = [
            Item(
                id=project.project_id,
                weight=project.cost,
                value=project.margin * (1 - risk_aversion * project.risk / 100),
                raw_value=project.margin,
                risk=project.risk,
            )
            for project in portfolio.projects
        ]

        optimizer = OptimizerFactory.create(optimizer_name)
        fallback_used = False

        try:
            result = optimizer.optimize(items=items, capacity=budget, **kwargs)
        except ProblemTooLargeError:
            if not fallback_to_greedy or optimizer_name == "greedy":
                raise
            optimizer = OptimizerFactory.create("greedy")
            result = optimizer.optimize(items=items, capacity=budget)
            fallback_used = True

        project_by_id = {
            project.project_id: project for project in portfolio.projects
        }
        selected_projects = [
            project_by_id[item.id]
            for item in result.selected_items
            if item.id in project_by_id
        ]

        actual_margin = sum(project.margin for project in selected_projects)
        average_risk = (
            sum(project.risk for project in selected_projects) / len(selected_projects)
            if selected_projects
            else 0.0
        )
        average_load = (
            sum(project.operational_load for project in selected_projects)
            / len(selected_projects)
            if selected_projects
            else 0.0
        )

        result.metadata.update(
            {
                "budget": budget,
                "project_count": len(portfolio.projects),
                "selected_count": len(selected_projects),
                "actual_total_margin": actual_margin,
                "average_risk": average_risk,
                "average_operational_load": average_load,
                "risk_aversion": risk_aversion,
                "fallback_to_greedy": fallback_used,
                "requested_algorithm": optimizer_name,
            }
        )
        return result
