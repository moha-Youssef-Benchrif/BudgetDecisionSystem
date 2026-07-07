from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.services.budget_service import BudgetService


def test_optimize_portfolio_within_budget():
    """Vérifie que l'optimisation choisit les projets maximisant la marge sous contrainte budgétaire."""
    # Arrange
    p1 = Project("P001", "Petit Budget Gros Gain", "A", margin=100000, risk=2)
    p2 = Project("P002", "Gros Budget", "B", margin=300000, risk=5)
    p3 = Project("P003", "Excellent ROI", "A", margin=50000, risk=0)
    
    portfolio = Portfolio(projects=[p1, p2, p3])
    
    # Act
    selected = BudgetService.optimize_portfolio(portfolio, max_budget=200000)
    
    # Assert
    assert p3 in selected
    assert p1 in selected
    assert p2 not in selected
    assert len(selected) == 2