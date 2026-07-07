from unittest.mock import Mock
from backend.models.portfolio import Portfolio
from backend.models.project import Project


def test_portfolio_initialization_defaults():
    """Ensure a new portfolio starts with an empty list of projects."""
    portfolio = Portfolio()
    assert portfolio.projects == []


def test_portfolio_initialization_with_projects():
    """Ensure a portfolio can be initialized with an existing list of projects."""
    mock_project_1 = Mock(spec=Project)
    mock_project_2 = Mock(spec=Project)
    
    portfolio = Portfolio(projects=[mock_project_1, mock_project_2])
    
    assert len(portfolio.projects) == 2
    assert mock_project_1 in portfolio.projects


def test_add_project():
    """Ensure projects can be added to the portfolio successfully."""
    portfolio = Portfolio()
    mock_project = Mock(spec=Project)

    portfolio.add_project(mock_project)

    assert len(portfolio.projects) == 1
    assert portfolio.projects[0] is mock_project


def test_total_margin_empty_portfolio():
    """Ensure total margin is 0.0 when the portfolio has no projects."""
    portfolio = Portfolio()
    assert portfolio.total_margin == 0.0


def test_total_margin_calculation():
    """Ensure total margin correctly sums up the margins of all projects."""
    project_1 = Mock(spec=Project, margin=1500.50)
    project_2 = Mock(spec=Project, margin=2500.00)
    project_3 = Mock(spec=Project, margin=-500.25)
    
    portfolio = Portfolio(projects=[project_1, project_2, project_3])

    assert portfolio.total_margin == 3500.25


def test_total_risk_empty_portfolio():
    """Ensure total risk is 0.0 when the portfolio has no projects."""
    portfolio = Portfolio()
    assert portfolio.total_risk == 0.0


def test_total_risk_calculation():
    """Ensure total risk correctly sums up the risks of all projects."""
    project_1 = Mock(spec=Project, risk=0.15)
    project_2 = Mock(spec=Project, risk=0.45)
    project_3 = Mock(spec=Project, risk=0.00)
    
    portfolio = Portfolio(projects=[project_1, project_2, project_3])

    assert portfolio.total_risk == 0.60