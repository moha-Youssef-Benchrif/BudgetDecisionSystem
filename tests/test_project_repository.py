from backend.models.project import Project
from backend.repositories.project_repository import ProjectRepository


def test_save_and_load_projects(tmp_path):
    """Vérifie l'écriture et la lecture JSON via un chemin temporaire."""
    # Arrange
    temp_file = tmp_path / "projects_test.json"
    repo = ProjectRepository(file_path=str(temp_file))
    
    projets_originaux = [
        Project("P001", "Migration Cloud", "Agile", 150000.0, 2.5),
        Project("P002", "Refonte CRM", "Waterfall", 90000.0, 1.0)
    ]
    
    # Act
    repo.save_all(projets_originaux)
    projets_charges = repo.load_all()
    
    # Assert
    assert len(projets_charges) == 2
    assert projets_charges[0].project_id == "P001"
    assert projets_charges[0].name == "Migration Cloud"
    assert projets_charges[1].margin == 90000.0