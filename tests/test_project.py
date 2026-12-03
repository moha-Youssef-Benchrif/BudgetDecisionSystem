import pytest

from backend.models.project import Project
from backend.optimizers.exceptions import InvalidInputError
from backend.validators.project_validator import ProjectValidator


def test_project_profitability_and_serialization():
    project = Project("P001", "ERP modernization", "Agile", 100_000, 160_000, 20, 30)
    assert project.profitability == pytest.approx(1.6)
    assert project.to_dict()["operational_load"] == 30.0


def test_project_validation_rejects_invalid_risk():
    project = Project("P001", "ERP", "Agile", 100, 150, 120)
    with pytest.raises(InvalidInputError):
        ProjectValidator.validate_project(project)
