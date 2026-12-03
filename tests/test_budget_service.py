import pytest

from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.services.budget_service import BudgetService


def portfolio_fixture() -> Portfolio:
    return Portfolio(
        [
            Project("P1", "A", "Agile", 100, 150, 10),
            Project("P2", "B", "Scrum", 120, 170, 50),
            Project("P3", "C", "Kanban", 80, 120, 20),
        ]
    )


def test_knapsack_selects_exact_best_portfolio():
    result = BudgetService.optimize_portfolio(
        portfolio_fixture(),
        budget=200,
        optimizer_name="knapsack",
    )
    assert {item.id for item in result.selected_items} == {"P2", "P3"}
    assert result.metadata["actual_total_margin"] == 290
    assert result.total_weight <= 200


def test_risk_aversion_changes_adjusted_objective():
    result = BudgetService.optimize_portfolio(
        portfolio_fixture(),
        budget=120,
        optimizer_name="knapsack",
        risk_aversion=1.0,
    )
    assert {item.id for item in result.selected_items} == {"P1"}


def test_monte_carlo_accepts_runtime_parameters():
    result = BudgetService.optimize_portfolio(
        portfolio_fixture(),
        budget=200,
        optimizer_name="monte_carlo",
        iterations=200,
        seed=7,
    )
    assert result.total_weight <= 200
    assert result.metadata["iterations"] == 200


def test_pareto_returns_non_dominated_solutions():
    result = BudgetService.optimize_portfolio(
        portfolio_fixture(),
        budget=220,
        optimizer_name="pareto",
    )
    assert result.pareto_front
    assert all("average_risk" in solution for solution in result.pareto_front)
