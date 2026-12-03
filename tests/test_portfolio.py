from backend.models.portfolio import Portfolio
from backend.models.project import Project


def make_project(project_id: str, cost: float, margin: float, risk: float) -> Project:
    return Project(project_id, project_id, "Agile", cost, margin, risk)


def test_portfolio_totals_and_lookup():
    p1 = make_project("P1", 100, 160, 20)
    p2 = make_project("P2", 80, 120, 30)
    portfolio = Portfolio([p1, p2])

    assert portfolio.total_cost == 180
    assert portfolio.total_margin == 280
    assert portfolio.average_risk == 25
    assert portfolio.get_project("p1") is p1


def test_remove_project_is_case_insensitive():
    portfolio = Portfolio([make_project("P1", 100, 160, 20)])
    portfolio.remove_project("p1")
    assert len(portfolio) == 0
